## ADDED Requirements

### Requirement: Required Checks Report on the Queue Commit

Every check that a ruleset requires MUST report on the commit that the merge queue builds, because the queue waits for each required check there and removes an entry that never gets one. A review check MUST NOT start a review round for a queued merge. It MUST report the result that the review check last gave on the queued pull request's head, and the run from the base branch MUST decide that result.

#### Scenario: Queued pull request with a passing review

- **WHEN** a pull request whose review check passed on its head enters the merge queue
- **THEN** the review check reports a pass on the queue commit, and no review round starts

#### Scenario: Newer failing review result

- **WHEN** the newest review result on the queued head failed, and an older one passed
- **THEN** the review check fails on the queue commit

#### Scenario: Required check without a queue run

- **WHEN** a ruleset requires a check that no workflow runs for a queued merge
- **THEN** the configuration test fails and names the check
