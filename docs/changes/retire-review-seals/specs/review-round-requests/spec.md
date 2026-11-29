## MODIFIED Requirements

### Requirement: Green Draft Starts the Funnel

The paid review MUST run before the pull request is marked ready.
The free lanes and the deterministic checks MUST run on every push to a same-repository pull request, draft or ready, and record their results in the ledger.
The controller MUST triage every green head of a same-repository pull request from the first push, and MUST start the funnel when its triage admits the head.
A fork pull request MUST reach the controller through an owner label only.
The ready flip MUST follow the clean verdict.
An agent MUST NOT apply a review label.

#### Scenario: Draft iteration

- **WHEN** an agent pushes to a same-repository draft and quality is green
- **THEN** the controller triages the head and, when admitted, runs the paid round without an owner action

#### Scenario: Marked ready after the verdict

- **WHEN** a draft is marked ready over a clean verdict
- **THEN** the controller rebuilds the ledger and starts no new round on the unchanged head

#### Scenario: Marked ready without a seal

- **WHEN** the session agent or the owner marks a draft ready, and no seal commit exists
- **THEN** the flip is valid, and the required checks still decide the merge

#### Scenario: Reopened pull request

- **WHEN** a pull request reopens
- **THEN** the controller treats the current head as a green head and applies the triage before any paid lane starts
