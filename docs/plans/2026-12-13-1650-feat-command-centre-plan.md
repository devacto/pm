---
title: Command Centre - Plan
type: feat
date: 2026-12-13
artifact_contract: ce-unified-plan/v1
artifact_readiness: implementation-ready
product_contract_source: ce-plan-bootstrap
execution: code
---

# Command Centre - Plan

## Goal Capsule

- Objective: the team opens one private web page, signs in with Google, and finds for every past BPI Challenge what was asked, who won and why, and our own copy of the questions, reports and data.
- Means: a static site served by one AWS Lambda behind a Google sign-in, with files in a private S3 bucket (KTD1, KTD2).
- Authority: the user's request in this session, then `CLAUDE.md`, then this plan.
- Stop conditions: stop and ask before creating AWS resources with credentials the user has not named for this project, and before sharing the site with anyone.
- Tail: commit to `master` and push (repo convention). No PR.

## Product Contract

### Summary

Build a private "command centre" website for the process-mining team. It opens with a headline summary of all ten BPI Challenges (2011–2020), then gives one page per challenge. Files the pages link to live in our own S3 bucket, so nothing depends on the organisers' websites staying up.

### Problem Frame

The catalog, data and winning reports exist only on one laptop, as JSON and loose files. Teammates cannot browse them, and the original challenge pages already survive only on the Wayback Machine. Nobody has written down why each winner won, which is the thing we most need before ICPM 2027.

### Requirements

Access

- R1. Only people on the team allowlist can see any page or file. Everyone else sees a sign-in page and nothing else.
- R2. Sign-in is "Sign in with Google". The allowlist holds exact email addresses. Domain-wide access is not supported, because it would defeat removing one person.
- R3. The owner can add or remove a teammate with one command and no redeploy. Removal takes effect within one minute.

Content

- R4. The home page gives, for each challenge, one line on what was asked, who won, and why they won.
- R5. Each challenge page shows the questions in the process owner's exact words plus a plain-words version.
- R6. Each challenge page shows the winning answer: approach, the answer to each question with page references, key findings and recommendations.
- R7. Each reason given for a win states its basis: the jury's words, a checkable fact about the report, or our own reading.
- R8. Each challenge page covers what surrounded the result: number of entries, jury, prize, other notable entries, and gaps we could not fill.
- R9. The home page includes a cross-year reading of what wins a BPI Challenge, marked as our reading.

Copies

- R10. Every file on disk under `data/raw/` and `data/interim/` is copied to S3 and downloadable from the site. The inventory comes from disk, because the manifests omit the Parquet files.
- R11. Every report PDF in `benchmarks/reports/` is copied to S3 and can be opened from the site.
- R12. A snapshot of each challenge page is copied to S3, and the full challenge text is shown on our own page.
- R13. Each data link shows file size and sha256, next to the original DOI.

Presentation

- R14. Pages are designed for a 13-inch MacBook Air (viewport about 1440×800) and stay usable down to 1280 wide.
- R15. Pages are built with the `impeccable` skill and use the house tokens in `.claude/skills/pm-paper/SKILL.md`.

### Scope Boundaries

- Out: running analyses, notebooks or dashboards in the site. It is a reference library.
- Out: BPI Challenge 2027 content. No data or questions are published yet. The home page states the two 2027 targets and dates only.
- Out: a custom domain. The site runs on the Lambda URL; a domain can be added later without code changes (KTD6).
- Deferred: editing content in the browser. Content changes go through the JSON files and a rebuild.

### Assumptions

- "Our gmail accounts" means individual Google accounts, some of them in a Workspace domain. Exact addresses cover both.
- The team is small (under 20 people), so one Lambda and stateless sessions are enough.
- Region is `ap-southeast-1`, the default in `~/.aws/config`.

### Outstanding Questions

- Blocking for deploy only: which AWS profile to use. The existing `default` and `vw-bedrock` keys are rejected by AWS. The user is creating a new profile.
- Blocking for sign-in only: a Google OAuth client ID and secret. Only the user can create these in Google Cloud Console.
- Deferred: the list of teammate emails.

## Planning Contract

### Key Technical Decisions

- KTD1. One Lambda with a Function URL serves everything. It keeps the whole system to one function and one bucket in the account the user already asked for. Rejected: CloudFront with Lambda@Edge and Cognito (four services for the same result); Cloudflare Access (needs a third set of credentials).
- KTD2. Files stay in a private S3 bucket with Block Public Access on. A download is a redirect to a presigned `GetObject` URL that expires in 60 seconds. The Lambda only signs exact keys listed in a manifest baked in at build time. Accepted limit: a signed link works for anyone who holds it during those 60 seconds, since the largest file (728 MB) cannot pass through the Lambda.
- KTD3. Sign-in is the OpenID Connect authorization-code flow with PKCE, state and nonce, all three bound to a short-lived signed cookie that is consumed at the callback. The ID token is verified with `jose` against Google's published keys. No hand-written cryptography beyond HMAC through `node:crypto`.
- KTD4. Sessions are stateless: an HMAC-signed cookie (`__Host-` prefix, HttpOnly, Secure, SameSite=Lax) valid for seven days. The allowlist is checked on every request, which is what makes removal immediate (R3).
- KTD5. The allowlist, the Google client secret and the session key live in SSM Parameter Store, never in git. The repo is public. The Lambda caches them for 60 seconds.
- KTD6. The public base URL comes only from the `PUBLIC_BASE_URL` setting, which `deploy.sh` fills from the stack output. Request headers never decide it. A custom domain later is a settings change.
- KTD7. Pages are generated ahead of time by a Python script with Jinja2 autoescaping, and bundled into the Lambda zip. Researched text comes from untrusted PDFs and web pages, so it is always escaped and no page runs inline script.
- KTD8. Infrastructure is one CloudFormation template, so the whole thing can be removed with one command. The S3 bucket is retained on stack deletion.
- KTD9. The Lambda has no development bypass. Local preview uses a separate dev server that mints a normal session cookie.
- KTD10. Researched content, page snapshots and built pages stay out of git, because the repo is public and the site is private. The private bucket holds the backup copy under `content/`. The schema, brief, templates and code are committed.

### High-Level Technical Design

```mermaid
flowchart LR
  B[Browser] -->|HTTPS| L[Lambda Function URL]
  L -->|no session| G[Google sign-in]
  G -->|code| L
  L -->|allowlist, secrets| P[(SSM Parameter Store)]
  L -->|pages bundled in zip| B
  L -->|/dl/key: 302 presigned, 60 s| S[(Private S3 bucket)]
  B -->|GET presigned URL| S
```

S3 layout: `data/raw/…`, `data/interim/…`, `reports/bpic<year>/{winner,other}/…`, `archive/bpic<year>/…`, each mirroring the local tree.

Build flow: `catalog/bpic.json` + `command-centre/content/bpic<year>.json` + the two manifests → `command-centre/build.py` → `command-centre/dist/` (HTML, CSS, fonts, `downloads.json`).

### Risks

- A flaw in the sign-in code exposes the site. Mitigation: tests for each rejection path (U3), plus a security review by a different model before deploy (U7).
- Researched summaries may state things the sources do not support. Mitigation: R7 basis labels, page references, and a second-model spot check of quotes and numbers against the PDFs (U7).
- Lambda Function URL permission rules changed in October 2025. Mitigation: check the current CloudFormation documentation while writing the template (U4).

## Implementation Units

### U1. Research content for ten challenges

- Goal: one sourced content file per year.
- Requirements: R4–R9, R12.
- Files: `command-centre/content/SCHEMA.md`, `command-centre/content/RESEARCH_BRIEF.md`, `command-centre/content/bpic2011.json` … `bpic2020.json`, `command-centre/content/overview.json`.
- Approach: one research agent per year on a cheaper model, following the brief. The cross-year reading in `overview.json` is written after all ten return.
- Test scenarios: every file parses; every `why_won` entry has a basis; every `jury` basis has a quote and a URL.
- Verification: `uv run python command-centre/build.py --check`.

### U2. Site builder and design

- Goal: generate the home page, ten challenge pages, a data page and the sign-in page.
- Requirements: R4–R9, R13–R15.
- Files: `command-centre/build.py`, `command-centre/templates/*.html`, `command-centre/static/site.css`, `command-centre/static/fonts/`, `PRODUCT.md`.
- Approach: Jinja2 with autoescape. Follow the `impeccable` skill for the design pass, then critique and audit. Fonts are self-hosted so the content security policy can stay at `'self'`.
- Test scenarios: build with a missing optional field; build with a year that has no winner (2016); a string containing `<script>` renders escaped.
- Verification: screenshots at 1440×900 and 1280×800.

### U3. Sign-in and file gateway

- Goal: the Lambda handler.
- Requirements: R1–R3, R10–R12.
- Files: `command-centre/app/src/app.mjs`, `command-centre/app/src/lambda.mjs`, `command-centre/app/dev-server.mjs`, `command-centre/app/test/app.test.mjs`, `command-centre/app/package.json`.
- Approach: `createApp(deps)` takes its Google, S3 and settings clients as arguments so tests can replace them (KTD3, KTD4, KTD9).
- Test scenarios: no cookie → redirect to sign-in; tampered cookie; expired cookie; email not on the list; email removed after sign-in; unverified email; wrong state; wrong nonce; `next` pointing off-site; `/dl/` key not in the manifest; path traversal in a static path; static asset served without a session only for the sign-in page's own CSS and fonts.
- Verification: `npm test` in `command-centre/app`.

### U4. Infrastructure and deploy script

- Goal: one command creates or updates everything.
- Requirements: R1, R3, R10.
- Files: `command-centre/infra/template.yaml`, `command-centre/deploy.sh`, `command-centre/team.sh`, `command-centre/deploy.conf.example`, `.gitignore`.
- Approach: CloudFormation for bucket, role, function and URL (KTD8). `deploy.sh` builds, zips and updates the function. `team.sh add|remove|list` edits the allowlist parameter.
- Verification: `aws cloudformation validate-template`; after deploy, `curl` to the URL returns the sign-in redirect and a direct S3 object URL returns 403.

### U5. Copies to S3

- Goal: data, reports and challenge-page snapshots in the bucket, verified.
- Requirements: R10–R13.
- Files: `command-centre/sync_s3.sh`, `command-centre/snapshot_pages.sh`, `command-centre/archive/MANIFEST.json`.
- Approach: build the inventory from disk, taking sha256 from the manifests where present and computing it otherwise. `aws s3 sync` with SHA-256 upload checksums. Then compare every object's size against the inventory.
- Verification: the script prints matched and mismatched counts; mismatched must be 0.

### U6. Docs and conventions

- Goal: a teammate can run it without this conversation.
- Files: `command-centre/README.md`, `CLAUDE.md` (layout table row).

### U7. Independent reviews

- Goal: a different model checks the two things most likely to be wrong.
- Approach: a security review of U3 and U4, and a fact check of U1 against the PDFs. Fix what they find.

## Verification Contract

- `uv run python command-centre/build.py --check` passes.
- `npm test` in `command-centre/app` passes.
- `aws cloudformation validate-template --template-body file://command-centre/infra/template.yaml` passes.
- Screenshots at 1440×900 and 1280×800 show no horizontal scroll and no clipped text.
- After deploy: signed-out request redirects to sign-in; a non-listed Google account is refused; a listed account reaches the home page; a data file and a report PDF download.

## Definition of Done

- All requirements hold on the deployed site, or the reply states exactly which ones wait on the user and what they need to do.
- No secret, email address or AWS account number is in git.
- Review findings are fixed or listed with a reason.
- No abandoned experiments remain in the diff.
