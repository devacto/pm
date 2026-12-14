---
title: Google OAuth identity vouching, Referrer-Policy logout CSRF, and SSM cache bypass in Command Centre Lambda
date: 2026-12-14
category: security-issues
module: command-centre OAuth, session, and download Lambda (command-centre/app/src/app.mjs, command-centre/app/src/lambda.mjs, command-centre/app/test/app.test.mjs)
problem_type: security_issue
component: infrastructure
symptoms:
  - "Same-origin POST /auth/logout form submissions in headless Chrome fail with HTTP 405 because referrer-policy: no-referrer causes browsers to send Origin: null"
  - "Checking only claims.email_verified === true on a Google ID token accepts Google accounts backed by external non-Google mailboxes that can change hands"
  - "Caching the SSM allowed_emails parameter for 60s lets a removed user mint a fresh 60s S3 presigned download URL on /dl/* during the cache window"
root_cause: logic_error
resolution_type: code_fix
severity: high
tags: [google-oauth, csrf, referrer-policy, ssm-cache, s3-presigned-url, lambda, security-review, headless-chrome]
---

# Hardening Google OAuth, Origin-checked sign-out, and presigned S3 downloads in `command-centre`

## Problem
Exposing an internal static-and-download site behind a custom Node.js Lambda handler (`command-centre/app/src/app.mjs`, `command-centre/app/src/lambda.mjs`) surfaced three auth and session-boundary pitfalls:
1. A strict `referrer-policy: no-referrer` header broke same-origin `POST /auth/logout` CSRF verification in real browsers even though unit tests passed.
2. Checking only `claims.email_verified === true` on a Google ID token would admit Google accounts backed by external non-Google mailboxes whose ownership can later change, or tokens with shared audiences/mismatched client bindings.
3. Mixing OAuth handshake state and active sessions under one signing scheme, or trusting a 60-second cached SSM allowlist before issuing 60-second presigned S3 URLs, created cookie-replay and stale-revocation windows.

## Symptoms
- Clicking the **Sign out** form (`command-centre/templates/base.html:24`, `POST /auth/logout`) in Chrome returned HTTP `405` (`Use the sign-out button`) because Chrome sent `Origin: null` under `referrer-policy: no-referrer`, failing `req.headers.origin !== baseUrl` (`command-centre/app/src/app.mjs:263`).
- Unit tests in `command-centre/app/test/app.test.mjs:414-424` missed the browser regression because they explicitly injected `headers: { origin: BASE }` while testing `origin: "null"` only as a negative case.
- A Google account registered with an external domain address (no `hd` claim) can carry `email_verified: true` in its ID token even after that external mailbox changes hands.
- Removing a user from SSM Parameter Store (`allowed_emails`) could leave them able to mint a 60-second presigned S3 URL (`DOWNLOAD_LINK_SECONDS = 60`, `command-centre/app/src/lambda.mjs:14`) for up to `SETTINGS_TTL_MS` (`60_000` ms, `command-centre/app/src/lambda.mjs:13`) if `/dl/*` relied on the cached allowlist.

## What Didn't Work
- **`referrer-policy: no-referrer` paired with exact `Origin === baseUrl` checks**: Chrome suppresses `Origin` to `"null"` on same-origin `POST` form submissions when `no-referrer` is active, locking real users out of sign-out while synthetic header tests stay green.
- **Relaxing `POST /auth/logout` to accept `Origin: "null"` or `GET`**: Accepting `Origin: "null"` would allow sandboxed iframes and privacy-stripped cross-site forms to forge sign-out requests; allowing `GET` enables trivial cross-site logout via `<img>` tags.
- **Skipping the settings cache globally**: Calling SSM `GetParametersCommand` uncached on every request (including unauthenticated hits to `/` or `/signin`) would let anonymous traffic hammer SSM Parameter Store.
- **Relying solely on `claims.email_verified === true`**: Google issues `email_verified: true` for non-Gmail consumer accounts bound to third-party email addresses where Google is not the ongoing mail authority.

## Solution
1. **Set `referrer-policy: same-origin` and verify sign-out in a real browser (`command-centre/app/src/app.mjs:23-25`, `command-centre/app/src/app.mjs:262-265`)**:
   - `SECURITY_HEADERS` sets `"referrer-policy": "same-origin"` (`command-centre/app/src/app.mjs:25`), preserving `Origin: <baseUrl>` on same-origin `POST` form submissions while sending nothing to third-party origins.
   - `POST /auth/logout` strictly enforces `method === "POST"` and `req.headers.origin === baseUrl`, returning `405` otherwise (`command-centre/app/src/app.mjs:262-265`), and clears `__Host-pm_session` with `Max-Age=0`.
   - Covered by unit tests (`command-centre/app/test/app.test.mjs:135-143`, `command-centre/app/test/app.test.mjs:414-424`) and verified manually in headless Chrome during this session (outside the unit test suite).

2. **Enforce Google mailbox authority and strict ID token claims (`command-centre/app/src/app.mjs:96-99`, `command-centre/app/src/app.mjs:196-220`)**:
   - `jwtVerify` validates RS256 signatures against Google's JWKS, issuer (`https://accounts.google.com` or `accounts.google.com`), `audience: settings.googleClientId`, clock expiry, and required `["exp", "iat", "sub", "aud"]` claims (`command-centre/app/src/app.mjs:12`, `command-centre/app/src/app.mjs:196-203`).
   - Additional checks reject multi-audience tokens (`Array.isArray(claims.aud) && claims.aud.length !== 1`), foreign `azp` (`claims.azp !== undefined && claims.azp !== settings.googleClientId`), empty `sub`, and mismatched `nonce` compared with `timingSafeEqual` via `sameString` (`command-centre/app/src/app.mjs:72-76`, `command-centre/app/src/app.mjs:204-210`).
   - `googleVouchesFor(claims, email)` (`command-centre/app/src/app.mjs:96-99`) permits sign-in only if `email` ends with `@gmail.com` / `@googlemail.com` or `claims.hd` is a non-empty string (Google Workspace), after `normaliseEmail` (`command-centre/app/src/app.mjs:87-89`) and `claims.email_verified === true` (`command-centre/app/src/app.mjs:216-220`).

3. **Bind `__Host-` cookies to distinct HMAC purposes and force a fresh SSM read before `/dl/*` (`command-centre/app/src/app.mjs:8-11`, `command-centre/app/src/app.mjs:41-69`, `command-centre/app/src/app.mjs:101-104`, `command-centre/app/src/app.mjs:282-299`)**:
   - `seal` / `unseal` (`command-centre/app/src/app.mjs:41-64`) compute HMAC-SHA256 over `${purpose}.${body}` and check expiry + signature with `timingSafeEqual`. OAuth PKCE/state/nonce payloads use `"oauth.v1"` (`__Host-pm_oauth`, 10-minute TTL, `command-centre/app/src/app.mjs:9-11`, `command-centre/app/src/app.mjs:150-152`), while sessions use `"session.v1"` (`__Host-pm_session`, 7-day TTL, `command-centre/app/src/app.mjs:8-10`, `command-centre/app/src/app.mjs:67-69`).
   - Both cookies are emitted via `cookie()` with `Path=/; HttpOnly; Secure; SameSite=Lax` and no `Domain` attribute (`command-centre/app/src/app.mjs:101-104`), satisfying `__Host-` prefix rules over `https://` `baseUrl` (`command-centre/app/src/app.mjs:117-119`).
   - `settingsLoader` (`command-centre/app/src/lambda.mjs:68-92`) caches SSM parameters for `SETTINGS_TTL_MS` (`60_000` ms) on normal requests, failing closed (`503`) if any parameter is missing, still set to `"not-set-yet"`, or `session_key.length < 32`.
   - Every authenticated request checks `settings.allowedEmails.has(session.email)` (`command-centre/app/src/app.mjs:137-143`). On `/dl/*`, only *after* `if (!session)` redirects unauthenticated visitors (`command-centre/app/src/app.mjs:277-280`), the handler runs `readSession(req, await getSettings({ fresh: true }))` (`command-centre/app/src/app.mjs:286-291`) before calling `presign` (`command-centre/app/src/app.mjs:230-236`, `command-centre/app/src/app.mjs:298`).

## Why This Works
- **`same-origin` preserves CSRF `Origin` checks without leaking referrers**: Same-origin `POST` forms include the exact site origin (`baseUrl`) for `req.headers.origin !== baseUrl`, while cross-origin navigations and subresource requests still receive no referrer.
- **Multi-layer OIDC validation prevents cross-app and external-mailbox spoofing**: Pinning `aud` length, `azp`, `nonce`, and `googleVouchesFor` ensures tokens were minted specifically for this OAuth flow and backed by a mailbox Google actively controls.
- **Purpose-prefixed HMACs and `__Host-` flags isolate cookie capabilities**: Prefixing the MAC input with `"oauth.v1."` vs `"session.v1."` makes `__Host-pm_oauth` mathematically invalid as `__Host-pm_session`, and `__Host-` locks both cookies to the exact HTTPS origin without subdomain cookie-tossing.
- **Post-auth fresh SSM read closes the download revocation gap safely**: Unauthenticated callers stop at `if (!session)` using the 60s cache, so only holders of a valid signed session can trigger `getSettings({ fresh: true })`, immediately blocking presigned S3 URLs (`60s` expiry) upon removal from `allowed_emails`.

## Prevention
- Verify browser-dependent HTTP headers (`Referrer-Policy`, `Content-Security-Policy`, `SameSite`, `__Host-` cookies) with a real headless browser flow covering sign-in, page loads, downloads, and `POST /auth/logout`—unit tests that supply synthetic `Origin` headers cannot catch browser header suppression.
- Never trust `email_verified` alone in Google OIDC allowlists unless external-mailbox Google accounts are explicitly desired; require `@gmail.com` / `@googlemail.com` or a non-empty `hd` claim.
- Pair cached authorization lists with a post-authentication `{ fresh: true }` re-check before minting irreversible or time-lived credentials such as presigned S3 URLs.
- Keep all security invariants covered in `command-centre/app/test/app.test.mjs`: `googleVouchesFor` (`238-265`), token claims (`190-236,267-271`), cross-purpose cookie replay (`285-296`), logout `Origin` enforcement (`414-424`), and fresh-read download racing (`355-380`).

## Related Issues
- [Attaching a Cloudflare custom domain via CloudFront and ACM in front of an OAuth-gated Lambda Function URL](../integration-issues/cloudfront-acm-cloudflare-custom-domain-lambda-function-url.md)
