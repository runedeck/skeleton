# Tasks

## 1. Implementation

- [x] 1.1 `review-correctness.yaml` runs on `merge_group`, and its mirror job reports `review/correctness` on the queue commit, in the root and `templates/base`
- [x] 1.2 The concurrency group keys a queue run by its queue branch
- [x] 1.3 `tests/test_review_configuration.py` checks that every required check has a `merge_group` run
- [x] 1.4 One `CHANGELOG.md` line

## 2. Verification

- [x] 2.1 `tests/test_review_configuration.py` passes, actionlint and zizmor report nothing
- [ ] 2.2 A pull request in a consumer passes through the merge queue after `copier update`

## 3. Record

- [ ] 3.1 Archive merges the delta into `docs/specs/`
