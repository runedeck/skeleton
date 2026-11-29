## ADDED Requirements

### Requirement: Pinned Controller

A consumer MUST call the review controller at a seer tag, never at a moving branch. The caller and the body MUST carry one protocol version. A mismatch MUST fail closed with a message that names both versions. A controller change reaches a consumer only with that consumer's template sync.

#### Scenario: Body ahead of the caller

- **WHEN** a consumer's caller passes protocol 2 and the tagged body speaks protocol 3
- **THEN** the run fails before triage and the message names both versions

### Requirement: Ceremony Contract

The cli MUST emit the ceremony contract as golden files: `ledger` check-run line, receipt, and staleness input, each with a negative sibling. Skeleton and seer tests MUST read those files and MUST NOT hand-write the shapes. A change to a writer MUST regenerate the files in the same pull request.

#### Scenario: Writer changes a field name

- **WHEN** the cli renames a ledger field and regenerates the contract
- **THEN** the skeleton test fails on the new file until its reader takes the new name

### Requirement: Owner-Facing Notices

A notice the controller posts to the owner MUST name lanes and rounds, never money. The coverage key `free lanes only` MAY stay as the machine-readable value.

#### Scenario: Stand-down notice

- **WHEN** the triage stands the lane down because a required check is not green
- **THEN** the notice says which check, names the lanes that ran, and offers `review:runeseer` as "force a runeseer round"
