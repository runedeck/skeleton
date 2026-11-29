## MODIFIED Requirements

### Requirement: Release Notes Attestation

Every pull request body MUST carry a Release Notes section with at least one entry, `- N/A` legal for work with no user-facing effect, and the release workflow MUST compile the sections of merged pull requests into the release body the owner signs over. A body edit MUST increment the ledger generation. A bot summary block that a review bot writes between its own markers is no body edit, and it MUST NOT move the generation. If the body changes at or after merge, release compilation MUST fail because the public API cannot attest the merge-time body.

#### Scenario: Missing section

- **WHEN** a pull request body has no Release Notes section
- **THEN** the quality check fails naming the requirement

#### Scenario: Body edited after ready

- **WHEN** the body changes after the pull request is marked ready
- **THEN** the ledger generation increments and the standing approval becomes stale

### Requirement: Merge and Release Ceremony

Approved work MUST enter `main` as a GitHub merge commit, and release tags MUST be annotated, signed by the owner, and verified before any release publishes.

#### Scenario: Merge preserves authorship

- **WHEN** a pull request merges
- **THEN** every commit keeps its model author and contributor trailers on `main`

#### Scenario: Release verification

- **WHEN** the release workflow runs for a `v*` tag
- **THEN** it verifies the tag signature against the signers the committed `KEYS` file pins before building, and fails on an unsigned or unknown signature

#### Scenario: Tag creation restricted

- **WHEN** an identity other than the owner attempts to create a `v*` tag
- **THEN** the tag rule refuses it

### Requirement: Owner Direct Push

The owner MAY push to the protected branch outside a pull request, as a fast-forward or a force push, through the repository admin bypass on both branch rulesets. The guarded push MUST run the same checks on such a push as on any other bookmark, and MUST NOT ask for a signature on the commits it adds.

#### Scenario: Signed direct push

- **WHEN** the owner pushes `main` directly with signed commits and the checks pass
- **THEN** the guarded push publishes it

#### Scenario: Unsigned commit in a direct push

- **WHEN** a direct push to `main` adds a commit without a signature and the checks pass
- **THEN** the guarded push publishes it as it does any other commit

#### Scenario: Feature branch push

- **WHEN** a push targets a branch other than the protected one
- **THEN** the guarded push runs the same checks and the pushed commits stay as authored

## REMOVED Requirements

### Requirement: Owner Attestation on Seals and Tags

**Reason**: The owner's key signs release tags only (owner decision, 2026-11-29). No open-seal or merge-seal is written.

**Migration**: Signed Tags and Trust Anchor and Merge and Release Ceremony keep the tag signature and its verification.

### Requirement: Merge-Seal Shape

**Reason**: No merge-seal is written.

**Migration**: The required checks decide the merge.

### Requirement: Owner-Seal Merge Check

**Reason**: The `owner-seal` check is gone, and the ruleset no longer requires it.

**Migration**: `quality` and `review/correctness` stay required.

### Requirement: Signing Queue Admission

**Reason**: Nothing waits for the owner's key before a merge, so no signing queue admits a head.

**Migration**: A clean `review/correctness` verdict and the other required checks admit the merge.

### Requirement: Direct Push Enforcement

**Reason**: A direct push to `main` no longer needs a signature.

**Migration**: Owner Direct Push keeps the admin bypass and the guarded push checks.
