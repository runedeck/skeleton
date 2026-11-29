# Tasks

## 1. Implementation

- [x] 1.1 Remove `owner-seal.yaml`, `scripts/verify-seal`, and `tests/verify-seal` from the root and `templates/base/`
- [x] 1.2 Remove the signature check from `.githooks/jj-push-bookmark.py`, and remove `scripts/verify-range-signatures` and its test
- [x] 1.3 Drop `owner-seal` from the required checks in both `ceremony-base.json` copies, and from both `zizmor.yml` copies
- [x] 1.4 Replace the signature tests in `tests/test_jj_push.py` with a test of an unsigned direct push, and update `tests/test_review_configuration.py`
- [x] 1.5 Remove the seal transport requirement and the open-seal wording from `review-funnel-hardening`
- [x] 1.6 One `CHANGELOG.md` entry

## 2. Verification

- [x] 2.1 `tests/test_review_configuration.py` passes
- [ ] 2.2 `tests/test_jj_push.py` passes on CI (jj 0.45.1). On jj 0.47.1 its fixture fails before and after this change
- [ ] 2.3 The guarded push pipeline with `REQUIRE_GATES=1`

## 3. Rollout

- [ ] 3.1 The owner applies the new `ceremony-base` ruleset to each repository
- [ ] 3.2 Each consumer takes the change through `copier update`

## 4. Record

- [ ] 4.1 Archive merges the deltas into `docs/specs/` and rewrites the three Purpose sections
