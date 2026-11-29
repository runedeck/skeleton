Makes `review/correctness` report on the merge-queue commit, so a queued pull request no longer times out.

## Plan

Change `queue-reports-required-checks`: proposal, one ADDED delta (`deterministic-merge-checks`), and tasks under `docs/changes/queue-reports-required-checks/`.

## Changes

- Adds a `merge_group` trigger to `review-correctness.yaml`, in the root and `templates/base`. On a queued merge, the `review/correctness` job reads its own results on the queued pull request's head, newest first. Each result must be green until it reaches one from a `pull_request_target` run, and that result decides. No review round starts.
- Keys the concurrency group of a queue run by its queue branch.
- Adds two tests to `tests/test_review_configuration.py`: every check that a ruleset requires has a `merge_group` run, and the queued-merge step reads its event values through `env`.
- Adds one `CHANGELOG.md` line.

## Testing

- `tests/test_review_configuration.py` passes. On `main`, the new check fails and names `review/correctness`.
- actionlint and zizmor report no findings on the workflow.
- A real pass through the merge queue waits for a consumer's `copier update`.

## Release Notes

- A pull request in the merge queue gets its `review/correctness` check and merges, instead of timing out.
