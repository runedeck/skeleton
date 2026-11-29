---
status: proposed
---

# Retire review seals

## Why

On 2026-11-29 the owner decided that the hardware key signs releases only. Agents push their own pull requests, and later they may merge them. The *[open-seal][OPENSEAL]* and the *[merge-seal][MERGESEAL]* put the key on every pull request twice. Each seal cost a key touch, often a paid review round on an empty seal commit, and a seal fault blocked the merge. The guarded push also refused a direct push to `main` until the owner signed every added commit.

## What Changes

- The session agent or the owner marks a draft ready after a clean verdict. No seal commit is written, and no key touch is part of the flip.
- The `owner-seal` workflow and `scripts/verify-seal` leave the root and `templates/base/`. The `ceremony-base` ruleset no longer requires the `owner-seal` check, so a pull request merges once `quality` and `review/correctness` pass.
- The guarded push runs the same checks on `main` as on any bookmark and asks for no signature. `scripts/verify-range-signatures` and its test go.
- Release tags stay owner-signed and verified: `KEYS`, `scripts/trusted-keys`, and `scripts/verify-release-tag` stay.
- The open change `review-funnel-hardening` loses its seal transport requirement and its open-seal wording.

## Capabilities

- sealed-review-ceremony (modified)
- owner-release-ceremony (modified)
- review-round-requests (modified)

## Impact

- Every consumer gets the change through `copier update`. Until a consumer updates, its own push hook still asks for the owner's signature on `main`, and its `owner-seal` check still runs.
- The owner applies the new `ceremony-base` ruleset to each repository. While a live ruleset still requires `owner-seal`, a pull request in that repository merges only through the admin bypass.
- The rune CLI removes `rune sign open`, `submit`, and `adopt` and the two seal request kinds in its own change. Its signing queue stays and takes release tags.
- The Purpose sections of the three specs still describe the seals. The archive rewrites them.

[OPENSEAL]: ../../specs/glossary/open-seal.md
[MERGESEAL]: ../../specs/glossary/merge-seal.md
