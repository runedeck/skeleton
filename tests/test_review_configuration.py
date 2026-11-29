"""Check the optional review configuration and its template copy."""

import json
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
COPIES = (ROOT, ROOT / "templates" / "base")


def label_job(root):
    return read_yaml(root / ".github/workflows/pr-lint.yaml")["jobs"]["labels"]


def read_yaml(path):
    return yaml.safe_load(path.read_text())


def read_json(path):
    return json.loads(path.read_text())


def triggers(workflow):
    # YAML 1.1 reads a bare `on` key as the boolean True.
    return workflow.get("on", workflow.get(True))


def rule(ruleset, kind):
    return next(entry for entry in ruleset["rules"] if entry["type"] == kind)


def label_script(root):
    return label_job(root)["steps"][0]["with"]["script"]


def provisioned_labels(root):
    script = label_script(root)
    array = script.split("const wanted = [", 1)[1].split("];", 1)[0]
    array = re.sub(r"^\s*//.*$", "", array, flags=re.MULTILINE)
    array = re.sub(r",\s*$", "", array)
    return json.loads("[" + array + "]")


class OptionalReviewConfigurationTests(unittest.TestCase):
    def test_status_suppression_preserves_inherited_review_policy(self):
        expected = {"inheritance": True, "reviews": {"review_status": False}}
        for root in COPIES:
            with self.subTest(root=root):
                self.assertEqual(read_yaml(root / ".coderabbit.yaml"), expected)

    def test_coderabbit_request_label_is_provisioned_once(self):
        for root in COPIES:
            with self.subTest(root=root):
                labels = provisioned_labels(root)
                self.assertEqual(
                    [entry for entry in labels if entry[0] == "review:coderabbit"],
                    [["review:coderabbit", "5319e7", "Summons a standalone CodeRabbit round"]],
                )
                self.assertEqual(len(labels), len({entry[0] for entry in labels}))

    def test_label_provisioning_preserves_other_lane_requests(self):
        for root in COPIES:
            with self.subTest(root=root):
                names = {entry[0] for entry in provisioned_labels(root)}
                self.assertTrue(
                    {
                        "review",
                        "review:cursor",
                        "review:macroscope",
                        "review:runeseer",
                    }.issubset(names)
                )

    def test_label_provisioning_does_not_apply_review_requests(self):
        for root in COPIES:
            with self.subTest(root=root):
                job = label_script(root)
                self.assertIn("github.rest.issues.updateLabel(", job)
                self.assertIn("github.rest.issues.createLabel(", job)
                self.assertNotRegex(job, r"\b(?:addLabels|setLabels|issue_number)\b")

    def test_repository_and_template_provision_the_same_labels(self):
        self.assertEqual(provisioned_labels(COPIES[0]), provisioned_labels(COPIES[1]))

    def test_quality_runs_these_regressions(self):
        workflow = read_yaml(ROOT / ".github/workflows/quality.yaml")
        commands = [step.get("run", "") for step in workflow["jobs"]["quality"]["steps"]]
        self.assertIn(
            "python3 -m unittest discover -s tests -p 'test_review_configuration.py' -v",
            commands,
        )

    def test_cascade_preserves_label_permissions_and_optional_token_independence(self):
        for root in COPIES:
            with self.subTest(root=root):
                workflow = read_yaml(root / ".github/workflows/review-cascade.yaml")
                self.assertEqual(workflow["permissions"]["pull-requests"], "write")
                self.assertEqual(workflow["permissions"]["issues"], "write")
                self.assertEqual(workflow["permissions"]["checks"], "read")
                job = next(job for job in workflow["jobs"].values() if "uses" in job)
                self.assertNotIn("RUNEWRIGHT_GITHUB_TOKEN", job["secrets"])
                self.assertEqual(
                    workflow["concurrency"]["cancel-in-progress"],
                    "${{ github.event.action == 'labeled' && github.event.label.name == 'review' }}",
                )
                self.assertEqual(
                    job["with"]["macroscope_correctness_check"],
                    "${{ vars.MACROSCOPE_CORRECTNESS_CHECK }}",
                )

    def test_optional_cursor_caller_has_no_head_checkout(self):
        for root in COPIES:
            with self.subTest(root=root):
                workflow = read_yaml(root / ".github/workflows/review-cursor.yaml")
                self.assertEqual(workflow["permissions"]["pull-requests"], "write")
                self.assertEqual(workflow["permissions"]["issues"], "write")
                self.assertIs(workflow["concurrency"]["cancel-in-progress"], False)
                self.assertEqual(list(workflow["jobs"]), ["summon"])
                job = workflow["jobs"]["summon"]
                self.assertEqual(
                    job["uses"],
                    "runedeck/seer/.github/workflows/review-cursor.yaml@main",
                )
                self.assertIn("review:cursor", job["if"])
                self.assertIn("skip:cursor", job["if"])
                self.assertNotIn("steps", job)

    def test_cascade_reaches_the_controller_on_ready_and_green_heads(self):
        # docs/specs/review-round-requests, Ready Starts the Funnel: the ready
        # event and each later head reach the controller without a label.
        for root in COPIES:
            with self.subTest(root=root):
                workflow = read_yaml(root / ".github/workflows/review-cascade.yaml")
                types = triggers(workflow)["pull_request_target"]["types"]
                self.assertTrue({"ready_for_review", "synchronize", "reopened", "labeled"}.issubset(types))
                jobs = workflow["jobs"]
                self.assertEqual(len(jobs), 1)
                job = next(iter(jobs.values()))
                self.assertIn("uses", job)
                self.assertNotIn("contains(github.event.pull_request.labels.*.name, 'review')", job["if"])
                self.assertIn("ready_for_review", job["if"])
                self.assertIn("synchronize", job["if"])
                self.assertIn("github.event.pull_request.draft == false", job["if"])

    def test_correctness_caller_reaches_the_controller_without_a_label(self):
        # docs/specs/review-round-requests, Green Draft Starts the Funnel:
        # the correctness caller, not only the cascade, forwards every push
        # to a same-repository pull request to the controller, whose triage
        # decides the spend. A label-gated caller here left the controller unreachable
        # on every consumer while the seer body carried it (cli #67).
        for root in COPIES:
            with self.subTest(root=root):
                workflow = read_yaml(root / ".github/workflows/review-correctness.yaml")
                types = triggers(workflow)["pull_request_target"]["types"]
                self.assertTrue(
                    {"ready_for_review", "synchronize", "reopened", "edited", "labeled"}.issubset(types)
                )
                review = workflow["jobs"]["review"]
                self.assertIn("uses", review)
                self.assertIn("synchronize", review["if"])
                self.assertIn("reopened", review["if"])
                self.assertIn("ready_for_review", review["if"])
                self.assertNotIn("contains(github.event.pull_request.labels.*.name, 'review:runeseer')", review["if"])
                # Green draft starts the funnel: no draft guard, no readiness
                # job, so the paid round runs before the pull request is ready.
                self.assertNotIn("draft == false", review["if"])
                self.assertNotIn("release", workflow["jobs"])
                self.assertIn("head.repo.full_name == github.repository", review["if"])

    def test_required_checks_bind_everyone(self):
        # docs/specs/sealed-review-ceremony, Owner Veto and Lane Independence,
        # and docs/specs/owner-release-ceremony, Owner Direct Push: the two
        # required checks bind every pull request, and the repository admin
        # role, the owner, bypasses both rulesets for a direct push. The
        # same bypass on both files matches the live rulesets, so the drift
        # report stays quiet.
        # docs/specs/deterministic-merge-checks, Deterministic Checks
        # Independent of Review: the merge queue is on, so `quality` is
        # reported twice, on the head by the push run and on the merge by
        # the merge_group run, and the ruleset requires the context.
        required = {"quality", "review/correctness"}
        admin = [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]
        for root in COPIES:
            with self.subTest(root=root):
                base = read_json(root / ".github/rulesets/ceremony-base.json")
                veto = read_json(root / ".github/rulesets/owner-veto.json")
                self.assertEqual(base["bypass_actors"], admin)
                checks = rule(base, "required_status_checks")["parameters"]["required_status_checks"]
                self.assertEqual({check["context"] for check in checks}, required)
                self.assertTrue(all(check["integration_id"] == 15368 for check in checks))
                queue = rule(base, "merge_queue")["parameters"]
                self.assertEqual(queue["merge_method"], "MERGE")
                self.assertEqual(queue["grouping_strategy"], "ALLGREEN")
                self.assertGreaterEqual(queue["check_response_timeout_minutes"], 60)
                self.assertEqual([r["type"] for r in veto["rules"]], ["pull_request"])
                self.assertIs(rule(veto, "pull_request")["parameters"]["require_code_owner_review"], True)
                self.assertEqual(veto["bypass_actors"], admin)
        for name in ("ceremony-base.json", "owner-veto.json"):
            with self.subTest(name=name):
                self.assertEqual(
                    read_json(COPIES[0] / ".github/rulesets" / name),
                    read_json(COPIES[1] / ".github/rulesets" / name),
                )

    def test_no_seal_workflow_remains(self):
        # docs/specs/owner-release-ceremony: the owner's key signs release
        # tags only, so no workflow checks a seal on a pull request.
        for root in COPIES:
            with self.subTest(root=root):
                self.assertFalse((root / ".github/workflows/owner-seal.yaml").exists())
                self.assertFalse((root / "scripts/verify-seal").exists())
                self.assertFalse((root / "scripts/verify-range-signatures").exists())

    def test_quality_proves_the_head_on_push_and_the_merge_in_the_queue(self):
        # docs/specs/deterministic-merge-checks: quality runs on push (the
        # head commit, the receipt source) and on merge_group (the queue's
        # merge). It never runs on pull_request, whose merge commit GitHub
        # pins at first run and never rebuilds on a base move.
        for root in COPIES:
            with self.subTest(root=root):
                quality = read_yaml(root / ".github/workflows/quality.yaml")
                events = triggers(quality)
                self.assertEqual(set(events), {"push", "merge_group"})
                self.assertNotIn("pull_request", events)
                self.assertEqual(events["merge_group"]["types"], ["checks_requested"])
                self.assertIn("gh-readonly-queue/**", events["push"]["branches-ignore"])
                steps = {step.get("name"): step for step in quality["jobs"]["quality"]["steps"]}
                # The event values reach the shell through env, never through
                # `${{ }}` inside `run:` (zizmor template-injection).
                pre_push = steps["Pre-push-stage checks"]
                self.assertEqual(pre_push["env"]["MERGE_BASE"], "${{ github.event.merge_group.base_sha }}")
                self.assertEqual(pre_push["env"]["MERGE_HEAD"], "${{ github.event.merge_group.head_sha }}")
                self.assertNotIn("${{", pre_push["run"])
                self.assertIn("merge_group", steps["Release notes attestation"]["if"])
                self.assertNotIn("pull_request", steps["Release notes attestation"]["if"])

    def test_every_required_check_reports_on_the_queue_commit(self):
        # docs/specs/deterministic-merge-checks: the merge queue waits for
        # every required context on the commit it builds. A context with no
        # merge_group producer never reports there, and the entry times out.
        for root in COPIES:
            with self.subTest(root=root):
                required = set()
                for path in sorted((root / ".github/rulesets").glob("*.json")):
                    for entry in read_json(path)["rules"]:
                        if entry["type"] == "required_status_checks":
                            required |= {c["context"] for c in entry["parameters"]["required_status_checks"]}
                reported = set()
                for path in sorted((root / ".github/workflows").glob("*.yaml")):
                    workflow = read_yaml(path)
                    if "merge_group" in (triggers(workflow) or {}):
                        reported |= {job.get("name", key) for key, job in workflow["jobs"].items()}
                self.assertTrue(required)
                self.assertEqual(required - reported, set())

    def test_queued_merge_reports_the_pull_request_side_result(self):
        # The queue commit gets review/correctness from the mirror's results
        # on the queued head, and the base-branch copy has the last word.
        for root in COPIES:
            with self.subTest(root=root):
                workflow = read_yaml(root / ".github/workflows/review-correctness.yaml")
                self.assertEqual(triggers(workflow)["merge_group"]["types"], ["checks_requested"])
                self.assertIn("github.event.merge_group.head_ref", workflow["concurrency"]["group"])
                self.assertIn("github.event_name == 'pull_request_target'", workflow["jobs"]["review"]["if"])
                steps = {step["name"]: step for step in workflow["jobs"]["review-context"]["steps"]}
                queued = steps["Queued merge"]
                self.assertEqual(queued["if"], "github.event_name == 'merge_group'")
                self.assertEqual(steps["Pull request"]["if"], "github.event_name != 'merge_group'")
                self.assertEqual(queued["env"]["QUEUE_REF"], "${{ github.event.merge_group.head_ref }}")
                self.assertNotIn("${{", queued["run"])
                self.assertIn('[ "$event" = "pull_request_target" ]', queued["run"])

    def test_draft_opens_after_the_deterministic_checks(self):
        # docs/specs/sealed-review-ceremony, First push opens a draft: the draft
        # re-enters on the completed Quality push run of the same repository,
        # so one push builds once, and it reads the proven head for one file.
        for root in COPIES:
            with self.subTest(root=root):
                workflow = read_yaml(root / ".github/workflows/draft-open.yaml")
                events = triggers(workflow)
                self.assertEqual(list(events), ["workflow_run"])
                self.assertEqual(events["workflow_run"]["workflows"], ["Quality"])
                self.assertEqual(events["workflow_run"]["types"], ["completed"])
                self.assertEqual(workflow["permissions"], {})
                jobs = workflow["jobs"]
                self.assertNotIn("checks", jobs)
                self.assertIn("workflow_run.conclusion == 'success'", jobs["existing"]["if"])
                self.assertIn("workflow_run.event == 'push'", jobs["existing"]["if"])
                self.assertIn("head_repository.full_name == github.repository", jobs["existing"]["if"])
                self.assertEqual(jobs["open"]["needs"], "existing")
                checkout = next(step for step in jobs["open"]["steps"] if "uses" in step and step["uses"].startswith("actions/checkout@"))
                self.assertEqual(checkout["with"]["ref"], "${{ github.event.workflow_run.head_sha }}")
                self.assertIs(checkout["with"]["persist-credentials"], False)
                create = next(step for step in jobs["open"]["steps"] if step.get("name") == "Open the draft")
                self.assertIn("--draft", create["run"])
                self.assertEqual(create["env"]["GH_TOKEN"], "${{ steps.runewright.outputs.token }}")
        self.assertEqual(
            read_yaml(COPIES[0] / ".github/workflows/draft-open.yaml"),
            read_yaml(COPIES[1] / ".github/workflows/draft-open.yaml"),
        )

    def test_repository_and_template_share_caller_contracts(self):
        for name in ("review-cursor.yaml", "review-cascade.yaml"):
            with self.subTest(name=name):
                workflows = [read_yaml(root / ".github/workflows" / name) for root in COPIES]
                for workflow in workflows:
                    # The root preserves its existing required-check job name.
                    # Compare the reusable caller contract independent of that name.
                    jobs = workflow["jobs"]
                    for key, job in list(jobs.items()):
                        if "uses" in job:
                            jobs["reusable-caller"] = jobs.pop(key)
                self.assertEqual(
                    workflows[0],
                    workflows[1],
                )


if __name__ == "__main__":
    unittest.main()
