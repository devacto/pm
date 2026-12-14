---
title: Attaching a Cloudflare custom domain via CloudFront and ACM in front of an OAuth-gated Lambda Function URL
date: 2026-12-14
category: integration-issues
module: command-centre custom domain and CDN (command-centre/infra/template.yaml, command-centre/deploy.sh, command-centre/deploy.conf.example, command-centre/app/src/app.mjs)
problem_type: integration_issue
component: infrastructure
symptoms:
  - "CloudFront forwarding the custom Host header or caching responses breaks Lambda Function URL routing and Google OAuth session cookies"
  - "Enabling CloudFront OAC on the Lambda Function URL rejects browser POST /auth/logout forms lacking x-amz-content-sha256, and omitting lambda:InvokeFunction causes 403 Forbidden"
  - "Proxying (orange cloud) ACM validation or CloudFront CNAME records in Cloudflare breaks certificate validation or custom-domain routing"
  - "aws acm wait certificate-validated times out after ~4 minutes on newly registered TLDs while TLD servers still return NXDOMAIN despite Cloudflare NS and RDAP records existing"
  - "Smoke-checking the custom domain with curl -I returns HTTP 405 Method Not Allowed because non-/static/ routes reject HEAD"
root_cause: config_error
resolution_type: code_fix
severity: high
tags: [cloudfront, acm, lambda-function-url, cloudflare, custom-domain, google-oauth, cloudformation, dns]
---

# Attaching a Cloudflare custom domain via CloudFront and ACM in front of an OAuth-gated Lambda Function URL

## Problem
AWS Lambda Function URLs do not natively bind custom domains or TLS certificates, so exposing an authenticated site on `https://pm.example.com` requires placing CloudFront in front of the Function URL while preserving Google OAuth callbacks, `__Host-` cookies, `POST /auth/logout` origin validation, and zero-cache semantics. External DNS on Cloudflare and newly registered TLDs add certificate-validation and local caching traps during initial cutover.

## Symptoms
- Routing `pm.example.com` straight to `*.lambda-url.<region>.on.aws` fails TLS and `Host` matching because Lambda Function URLs only answer for their generated `*.lambda-url.<region>.on.aws` hostname.
- Default CloudFront caching or origin-request policies strip `Cookie`, `Origin`, or OAuth query parameters (`state`, `code`), or cache private HTML, `302` redirects, and `Set-Cookie` headers.
- Enabling Cloudflare's orange-cloud proxy on the ACM validation CNAME or the root `@` CNAME breaks ACM DNS validation or causes SSL mismatches / double-proxying in front of CloudFront.
- `aws acm wait certificate-validated` times out after ~4 minutes (`Max attempts exceeded`) on a brand-new domain even though RDAP and `dig @<cloudflare-ns>` show the domain and validation CNAME.
- `curl -I https://pm.example.com/` returns HTTP `405` against a healthy app, and testing the hostname before adding the root CNAME causes subsequent `curl` checks to fail with `NXDOMAIN` for up to the SOA minimum TTL.

## What Didn't Work
- **CloudFront OAC (`AWS_IAM`) on the Function URL**: breaks browser `POST` form submissions (`POST /auth/logout` in `command-centre/app/src/app.mjs:262-265`) because CloudFront requires signed `POST` payloads to carry `x-amz-content-sha256`, which standard HTML forms do not send.
- **Forwarding the viewer `Host` header to Lambda**: Lambda Function URLs reject requests whose `Host` header is `pm.example.com` instead of `*.lambda-url.<region>.on.aws`.
- **Using `curl -I` (`HEAD`) for smoke checks**: `command-centre/app/src/app.mjs:266` rejects every non-`GET` method on non-`/static/` paths outside `/auth/logout` with HTTP `405` (`That action is not supported`), while `/static/*` returns `404` for non-`GET` (`command-centre/app/src/app.mjs:242-244`).
- **Proxied (orange-cloud) Cloudflare records**: hides the ACM `_<hash>.pm.example.com` validation CNAME behind Cloudflare's proxy and puts Cloudflare TLS termination in front of CloudFront.

## Solution
1. **Gate a CloudFront distribution on a custom-domain condition in `command-centre/infra/template.yaml`**:
   - Parameters `CustomDomain` and `AcmCertificateArn` (must match `arn:aws:acm:us-east-1:[0-9]{12}:certificate/[a-z0-9-]+`) drive the `HasCustomDomain` condition (`command-centre/infra/template.yaml:22-36`), so stacks without a custom domain deploy unchanged.
   - `SiteDistribution` (`command-centre/infra/template.yaml:167-210`) lives in the `ap-southeast-1` stack while referencing the `us-east-1` ACM certificate (`command-centre/infra/template.yaml:179-182`).
   - Extract the Function URL hostname cleanly without hardcoding a string using `!Select [2, !Split ["/", !GetAtt SiteUrl.FunctionUrl]]` (`command-centre/infra/template.yaml:185`), stripping `https://` and the trailing slash.

2. **Pair `Managed-CachingDisabled` with `Managed-AllViewerExceptHostHeader` (`command-centre/infra/template.yaml:206-210`)**:
   - `CachePolicyId: 4135ea2d-6df8-44a3-9df3-4b5a84be39ad` (`Managed-CachingDisabled`) prevents CloudFront from caching private pages, `302` OAuth/presigned redirects, or `Set-Cookie` responses.
   - `OriginRequestPolicyId: b689b0a8-53d0-40ab-baf2-68738e2966ac` (`Managed-AllViewerExceptHostHeader`) forwards `Cookie` (`__Host-pm_oauth`, `__Host-pm_session`), `Origin`, `Referer`, and OAuth `state`/`code` query parameters while letting CloudFront set `Host` to the Function URL hostname.
   - `AllowedMethods` includes `POST` (`command-centre/infra/template.yaml:194-201`) so `POST /auth/logout` reaches Lambda.

3. **Keep `AuthType: NONE` with dual Lambda permissions (`command-centre/infra/template.yaml:143-165`)**:
   - `SiteUrl` uses `AuthType: NONE` (`command-centre/infra/template.yaml:147`) and relies on app-level enforcement in `command-centre/app/src/app.mjs`: Google OAuth + allowlist check (`168-228`), `__Host-` cookies (`8-9,101-104`), and `req.headers.origin !== baseUrl` on `POST /auth/logout` (`262-265`).
   - Include both `lambda:InvokeFunctionUrl` (`FunctionUrlAuthType: NONE`, `152-158`) and `lambda:InvokeFunction` (`InvokedViaFunctionUrl: true`, `159-165`).

4. **Wire `PUBLIC_BASE_URL` and stack outputs in `command-centre/deploy.sh`**:
   - Pass `CustomDomain` and `AcmCertificateArn` to CloudFormation (`command-centre/deploy.sh:48-49`), configured via `command-centre/deploy.conf.example:10-12`.
   - When `CUSTOM_DOMAIN` is set and `PUBLIC_BASE_URL` is unset, `deploy.sh` defaults `PUBLIC_BASE_URL="https://$CUSTOM_DOMAIN"` (`command-centre/deploy.sh:54-56`), which `app.mjs` uses for the OAuth `redirect_uri` (`${baseUrl}/auth/callback`, `command-centre/app/src/app.mjs:120`) and logout `Origin` check (`command-centre/app/src/app.mjs:263`).
   - Print `CloudFrontDomain` (`dxxxxxxxxxxxxx.cloudfront.net`) from the stack outputs (`command-centre/deploy.sh:99-102`, `command-centre/infra/template.yaml:216-219`) for DNS setup.

5. **Configure Cloudflare DNS as DNS-only and verify TLD delegation before ACM wait**:
   - Set both the ACM validation CNAME and the root `@` CNAME (`pm.example.com -> dxxxxxxxxxxxxx.cloudfront.net`) to **DNS only (grey cloud)** in Cloudflare.
   - For brand-new domains on TLDs with batched zone reloads (observed on `.team` / Identity Digital), verify TLD delegation directly before waiting on ACM:
     ```bash
     dig @v0n0.nic.<tld> pm.example.com NS
     ```
     Only run `aws acm wait certificate-validated --region us-east-1 --certificate-arn ...` once the TLD nameservers return the Cloudflare NS delegation.
   - Smoke-test CloudFront before DNS propagation or negative-cache expiry using `--resolve` and `GET` (never `HEAD`/`-I`):
     ```bash
     curl --resolve pm.example.com:443:<cloudfront-ip> -sS -D - -o /dev/null https://pm.example.com/
     ```
     Expect `302` redirecting to `/signin`.

## Why This Works
- CloudFront terminates TLS for `pm.example.com` with the `us-east-1` ACM certificate while rewriting only the `Host` header to `*.lambda-url.<region>.on.aws`, so Lambda Function URL routing succeeds without breaking `__Host-` cookies (which require HTTPS and no `Domain` attribute, matching `pm.example.com` end-to-end) or `Origin` checks (`Origin: https://pm.example.com` matches `PUBLIC_BASE_URL`).
- Disabling caching at CloudFront aligns with `app.mjs`'s `"cache-control": "no-store"` response header (`command-centre/app/src/app.mjs:125`) and ensures every authenticated request executes `readSession` against `allowed_emails`.
- Grey-cloud Cloudflare CNAME flattening at `@` resolves `pm.example.com` straight to CloudFront IPs without double TLS termination or breaking ACM's DNS-01 lookup.
- Querying the TLD registry nameserver distinguishes "registrar accepted domain" (RDAP) from "TLD zone published delegation" (what ACM's recursive resolver sees), avoiding premature ACM wait timeouts.

## Prevention
- Add `https://pm.example.com/auth/callback` to the Google Cloud Console OAuth client's authorised redirect URIs before flipping `PUBLIC_BASE_URL` / `CUSTOM_DOMAIN`.
- Do not test `https://pm.example.com` from a browser or `curl` until the root `@` CNAME is created in Cloudflare, or local resolvers will cache `NXDOMAIN`/`NODATA` for the SOA minimum TTL (e.g., 1800s); use `curl --resolve` for pre-DNS verification and always send `GET` rather than `-I`.
- Keep CloudFront ACM certificates in `us-east-1` even when the application stack (`Bucket`, `SiteFunction`, `SiteDistribution`) deploys in `ap-southeast-1`.

## Related Issues
- None yet.
