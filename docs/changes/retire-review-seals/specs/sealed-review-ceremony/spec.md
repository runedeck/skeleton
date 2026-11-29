## ADDED Requirements

### Requirement: Draft by the App, Ready After Review

A ceremony pull request MUST open as a draft under the `runewright` app identity on the first push of a branch that passes the deterministic checks, with the ceremony body the session agent wrote. The session agent or the owner MAY mark the draft ready once the review verdict on its head is clean. The flip writes no seal and needs no key touch.

#### Scenario: First push opens a draft

- **WHEN** an agent pushes a ceremony branch and the deterministic checks pass
- **THEN** the app opens a draft pull request with the agent's ceremony body

#### Scenario: Agent readies after a clean verdict

- **WHEN** the review verdict on the draft head is clean and the session agent marks the draft ready
- **THEN** the pull request becomes ready with no seal commit, and the controller starts no new round on the unchanged head

## MODIFIED Requirements

### Requirement: App Identity Scope

The app MUST act only server-side, from workflow-minted tokens, and holds contents, pull-request, and issue write only. It bypasses no branch rule.

#### Scenario: App token scope

- **WHEN** a workflow mints the app token to open or update a draft
- **THEN** the token carries contents, pull-request, and issue write only, and no branch rule is bypassed

### Requirement: Owner Veto

Work authored by anyone other than the owner MUST require the owner's code-owner review before merging, while the owner's own pull requests MUST merge on the owner's action alone, with every required check binding both cases.

#### Scenario: Another contributor's pull request

- **WHEN** a pull request is authored by anyone other than the owner
- **THEN** `CODEOWNERS` routes required review to the owner, no metered *[agentic review lane][AGENTICREVIEWLANE]* runs on it, and the merge waits for the owner's approval

#### Scenario: The owner's own pull request

- **WHEN** the owner authors or readies a pull request
- **THEN** it merges on the owner's action without an approval object, through the repository admin bypass

#### Scenario: Checks bind everyone

- **WHEN** any same-repository pull request fails a required check
- **THEN** the merge is refused regardless of who authored it

### Requirement: Ledger Thread Sources

Threads MUST be read from the platform API by lane login. The platform's resolved flag MUST NOT be a source. A thread from a login the lane table does not name MUST be kept for disposition and MUST grant no approval authority. Any new thread or lane status change MUST increment the generation. The lane table MUST be read from the protected default branch, never from the candidate tree. The template MUST carry the lane table as `.github/lanes.json`, and a consumer without one MUST be served the controller revision's own copy.

#### Scenario: Late thread

- **WHEN** a lane posts a thread after a verdict was recorded for the head
- **THEN** the generation increments, the standing approval for the previous generation becomes stale, and one more adjudication is permitted on the same head

#### Scenario: Unknown reviewer

- **WHEN** a review thread arrives from a login absent from the lane table
- **THEN** the thread enters the ledger for disposition and the ledger records no lane status for it

### Requirement: Lane Independence

No vendor lane MUST be named as required in the ruleset. The required checks are the deterministic checks and the controller's `review/correctness`. The ledger and the ruleset MUST function with any lane off, and every expected lane MUST have a recorded status on every head. Adding or removing a lane MUST be one row in the lane table on the protected branch.

#### Scenario: Every lane off

- **WHEN** no vendor lane reports on a head
- **THEN** the ledger records each expected lane as `skipped` or `ineligible`, the check reports `free lanes only`, and the merge still requires every required check

#### Scenario: Lane removed

- **WHEN** a lane's row is removed from the lane table
- **THEN** the ledger stops expecting it and no requirement elsewhere changes

## REMOVED Requirements

### Requirement: Draft by the App, Ready by the Owner

**Reason**: The owner's key no longer readies a pull request (owner decision, 2026-11-29).

**Migration**: Draft by the App, Ready After Review replaces it.

### Requirement: No Ready Without a Seal

**Reason**: No seal exists to check. The key signs release tags only.

**Migration**: Mark the draft ready after a clean verdict. The required checks still decide the merge.

[AGENTICREVIEWLANE]: ../../../../specs/glossary/agentic-review-lane.md
