---
title: "Design-hook ignores for private drafts: use --local, or the private path lands in the tracked config"
date: 2026-12-21
category: workflow-issues
module: design hook config (.impeccable/, drafts/)
problem_type: workflow_issue
component: tooling
severity: medium
applies_when:
  - "the impeccable design hook flags a git-ignored private draft and a sanctioned exception is needed"
  - "adding any impeccable hooks ignore-value, ignore-file or ignore-rule in this public repo"
symptoms:
  - "git status shows .impeccable/config.json modified right after an ignore-value call"
  - "the tracked config now holds a private drafts/ folder name and the reason text"
tags: [impeccable, design-hook, ignore-value, public-repo, private-drafts, git-ignored]
---

# Design-hook ignores for private drafts: use --local

## Context

This repo is public. `drafts/` is git-ignored and holds private documents, and folder names there can contain a partner's name. The impeccable design hook runs its detector after HTML edits and at the end of a turn. Its project config `.impeccable/config.json` is tracked in git. `.impeccable/config.local.json` is git-ignored. The skill is installed globally and `impeccable` is not on PATH, so the script is `~/.claude/skills/impeccable/scripts/impeccable`.

The hook flagged a private one-page draft twice. `kicker-above-heading` was right: we had added `letter-spacing: 0.08em` to a small uppercase brand line, and removing it cleared the finding. `tight-leading` was a single-line byline whose line height was copied on purpose from a PDF the user supplied and asked us to follow. That one is a sanctioned exception.

## Guidance

1. Fix real findings first. Ignore only what is a sanctioned exception, and name the evidence.
2. Any ignore whose `--file` path or `--reason` refers to something under a git-ignored or private folder must use `--local`. The skill's reference says the default scope is shared and `--local` is for private exceptions, so the default is wrong for drafts here.
3. `ignore-value <rule> "*"` needs at least one `--file`; a bare `"*"` is refused. Scope it to the one file, never the folder or the whole rule.
4. Keep names out of the `--reason` text too. Even the local file can be shown in a terminal or pasted into a review.
5. After any `impeccable hooks ignore-*` call, run `git status --short .impeccable/` before doing anything else.
6. If `.impeccable/config.json` had other uncommitted edits, do not use `git checkout`. Remove only the new entry by hand.

## Why This Matters

The default scope is shared. The first attempt wrote the private draft's path, folder name included, and the reason text into the tracked config. `git status` showed it modified. Committed and pushed, it would have published the private folder name in a public repo.

## When to Apply

Every time you add a design-hook exception in this repo for a file under `drafts/` or any other git-ignored folder. Shared scope is only for files that are themselves public.

## Examples

Wrong (default scope is shared, so the path lands in the tracked file):

```bash
impeccable hooks ignore-value tight-leading "*" --file drafts/<date>-<slug>/page.html --reason "..."
```

Recovery, when the tracked file had no other uncommitted change:

```bash
git checkout -- .impeccable/config.json
```

Right:

```bash
impeccable hooks ignore-value tight-leading "*" --local --file drafts/<date>-<slug>/page.html --reason "<who decided: evidence, no names>"
```

Checks that confirmed it:

- `git status --short` no longer listed `.impeccable/config.json`.
- `git check-ignore -q .impeccable/config.local.json` succeeded.
- Running the detector on the file returned no findings.

## Related

- [Headless Chrome HTML-to-PDF slide and PNG layout pitfalls](headless-chrome-pdf-slide-and-png-collage-rendering.md), the other draft-rendering learning in this folder.
