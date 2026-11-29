---
status: proposed
---

# Queue reports required checks

## Why

The `ceremony-base` ruleset turns on the merge queue and requires `quality` and `review/correctness`. The queue waits for every required check on the commit it builds. Only `quality.yaml` runs on `merge_group`, so nothing reports `review/correctness` there, and each entry leaves the queue after the 60-minute check timeout. The live rulesets on cli, deck, and skeleton have the same queue and the same required checks. runedeck/cli#92 found the fault.

## What Changes

- `review-correctness.yaml` runs on `merge_group`, in the root and in `templates/base`. The mirror job reports `review/correctness` on the queue commit from its own results on the queued pull request's head, and the result from the base-branch copy decides. A queued merge starts no review round.
- The concurrency group of a queue run is its queue branch, so two queued entries do not share one group.
- `tests/test_review_configuration.py` fails when a check that a ruleset requires has no `merge_group` run.
- `CHANGELOG.md` gains one line.

## Capabilities

- deterministic-merge-checks (modified)

## Impact

- One workflow in two copies, one test file, and `CHANGELOG.md`. Consumers get the workflow through `copier update`.
