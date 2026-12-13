# pm command centre

A private website for the team: every past BPI Challenge with its questions, the winning answer, why it won, and our own copies of the data, reports and source pages. Sign-in is with Google and only works for addresses on the team list. Those addresses must be Gmail or Google Workspace accounts.

Plan and decisions: [docs/plans/2026-12-13-1650-feat-command-centre-plan.md](../docs/plans/2026-12-13-1650-feat-command-centre-plan.md).

## How it fits together

| Piece | Where | What it does |
|---|---|---|
| Research | `content/bpic<year>.json`, `content/overview.json` | One sourced file per year, written to `content/SCHEMA.md` by following `content/RESEARCH_BRIEF.md` |
| Builder | `build.py`, `templates/`, `static/` | Joins the catalog, the research and the files on disk into static pages in `dist/` and a file list in `inventory.json` |
| App | `app/src/` | One Lambda: Google sign-in, session check on every request, pages, and 60-second download links |
| AWS | `infra/template.yaml`, `deploy.sh` | A private S3 bucket, the Lambda and its URL, as one CloudFormation stack |
| Copies | `snapshot_pages.py`, `sync_s3.py` | Save the source web pages, then copy every file to the bucket and check each one's size and SHA-256 |

The research files, the saved pages and the built site are **not in git**. This repo is public and the site is private. Their backup is the `content/` and `archive/` folders in the bucket. To restore on a new machine, copy `content/` back to `command-centre/content/`, `archive/` back to `command-centre/archive/`, and `content/archive-manifest.json` to `command-centre/archive/MANIFEST.json`.

## First-time setup

1. Create an AWS profile that may create CloudFormation stacks, IAM roles, Lambda functions, S3 buckets and SSM parameters.
2. `cp command-centre/deploy.conf.example command-centre/deploy.conf` and fill in the profile, region and bucket name.
3. `python3 -I command-centre/snapshot_pages.py` to save our copies of the source pages. `deploy.sh` stops if a year has no saved challenge page.
4. `command-centre/deploy.sh`. It prints the site address. Until step 6 is done the site answers "temporarily unavailable".
5. In Google Cloud Console, under APIs & Services → Credentials, create an OAuth client ID of type "Web application". Add the address from step 4 plus `/auth/callback` as an authorised redirect URI. If your Google Workspace owns the project, set the consent screen's user type to "Internal" so only your organisation's accounts can even start a sign-in.
6. `command-centre/team.sh google` and paste the client ID and secret.
7. `python3 -I command-centre/sync_s3.py --bucket <bucket> --profile <profile>` to copy the files (about 2 GB).

## Everyday commands

```bash
command-centre/team.sh list                    # who can sign in
command-centre/team.sh add ana@gmail.com       # works within a minute, no redeploy
command-centre/team.sh remove ana@gmail.com
command-centre/team.sh sign-everyone-out

uv run command-centre/build.py --check         # validate the research files
uv run command-centre/build.py                 # rebuild pages and inventory
(cd command-centre/app && npm run dev)         # preview at http://localhost:4173, no Google needed
(cd command-centre/app && npm test)            # sign-in and access tests
(cd command-centre/app && npm run dev -- --gate)  # the same, with the sign-in wall on
command-centre/deploy.sh                       # publish pages and code
```

After changing a research file: rebuild, preview, `deploy.sh`, then `sync_s3.py` so the backup copy follows.

## Adding a year

1. Add the year to `catalog/sources/` and rebuild the catalog.
2. Give an agent the year and `content/RESEARCH_BRIEF.md`. It writes `content/bpic<year>.json`.
3. `python3 -I command-centre/snapshot_pages.py`, then build, deploy and sync.

## Security notes

- Every page and download needs a valid session for an address on the list. The list is checked on every request from a copy at most 60 seconds old, so removing someone closes the pages to them within a minute.
- Only Gmail addresses and Google Workspace accounts can sign in. Google lets anyone make a Google account with an outside mailbox, and such an account can stay "verified" after the mailbox changes hands, so those are refused even when listed.
- A download link is a signed S3 address that works for 60 seconds for whoever holds it. The list is read afresh before each link is made, so a removed person gets no new link. A link made in the last minute, and a download already running, still finish. That is the one accepted limit: the largest log is 728 MB and cannot pass through the Lambda.
- Change the team list from one place at a time. `team.sh` notices if two changes collided and tells you to check.
- The Lambda has no development bypass. `app/dev-server.mjs` is for local preview and is never deployed.
- Secrets (Google client secret, session key) and the team list live in SSM Parameter Store under `/pm-command-centre/`. None of them is in git, and the scripts hand them to AWS in a private temporary file, never on a command line.
- `snapshot_pages.py` only fetches from public internet addresses. A source that redirects to this machine or a private network is refused.
- Saved web pages and reports are untrusted files. They are only ever offered as downloads from the bucket's own address, never rendered as part of the site.

## Removing everything

`aws cloudformation delete-stack --stack-name pm-command-centre` removes the Lambda, its URL and its role. The bucket is kept on purpose; empty and delete it by hand if you really want the copies gone. Delete the parameters under `/pm-command-centre/` too.
