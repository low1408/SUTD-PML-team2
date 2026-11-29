"""The automatic CI and the manual deploy are wired as designed (docs/cicd.md)."""

import unittest
from pathlib import Path

import yaml
from workflow_helpers import load_workflow, workflow_steps

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def load(name):
    return load_workflow(name)


RULES = yaml.safe_load((ROOT / "ci" / "change_rules.json").read_text(encoding="utf-8"))


class TestsWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tests = load("tests.yml")
        self.jobs = self.tests["jobs"]

    def test_it_runs_on_changes_and_keeps_the_manual_button(self):
        triggers = self.tests["on"]
        for name in ("pull_request", "push", "schedule", "workflow_dispatch"):
            self.assertIn(name, triggers)
        self.assertIn("run_everything", triggers["workflow_dispatch"]["inputs"])

    def test_the_change_job_has_one_output_per_ci_job_in_the_rules(self):
        self.assertEqual(set(self.jobs["changes"]["outputs"]), set(RULES["all_ci_jobs"]))

    def test_every_scoped_job_waits_for_the_classification_and_checks_its_own_flag(self):
        mapping = {"unit": "unit", "docker-image": "docker", "cloudformation": "cloudformation", "audit": "audit", "workflows": "workflows"}
        for job, flag in mapping.items():
            self.assertEqual(self.jobs[job]["needs"], "changes", job)
            self.assertEqual(self.jobs[job]["if"], f"needs.changes.outputs.{flag} == 'true'", job)

    def test_the_patient_data_guard_always_runs(self):
        self.assertNotIn("changes", str(self.jobs["guard"].get("needs", "")))
        self.assertIn("schedule", self.jobs["guard"]["if"])   # skipped only for the weekly audit run

    def test_ci_ok_waits_for_every_other_job_and_runs_even_when_some_are_skipped(self):
        others = set(self.jobs) - {"ci-ok"}
        self.assertEqual(set(self.jobs["ci-ok"]["needs"]), others)
        self.assertEqual(self.jobs["ci-ok"]["if"], "always()")

    def test_the_weekly_scan_runs_only_the_audit(self):
        text = (WORKFLOWS / "tests.yml").read_text(encoding="utf-8")
        schedule = text[text.index("schedule)"):text.index(";;", text.index("schedule)"))]
        self.assertIn("ci_audit=true", schedule)
        self.assertNotIn("ci_unit=true", schedule)

    def test_the_audit_covers_all_four_locked_targets(self):
        self.assertIn("scoring lambda training tools", (WORKFLOWS / "tests.yml").read_text(encoding="utf-8"))


class ImagePrebuildTests(unittest.TestCase):
    def setUp(self):
        self.tests = load("tests.yml")
        self.images = self.tests["jobs"]["prebuild-images"]
        self.text = (WORKFLOWS / "tests.yml").read_text(encoding="utf-8")

    def test_it_prebuilds_only_for_main_pushes_needing_images(self):
        condition = self.images["if"]
        self.assertIn("github.event_name == 'push'", condition)
        self.assertIn("needs.changes.outputs.docker == 'true'", condition)
        self.assertIn("vars.AUTO_PREBUILD != 'false'", condition)
        self.assertEqual(self.images["environment"], "dev")

    def test_it_can_be_switched_off_and_skips_when_there_is_no_stack(self):
        self.assertEqual(self.images["needs"], "changes")
        self.assertIn("describe-stacks", self.text)
        self.assertIn("steps.stack.outputs.exists == 'true'", self.text)

    def test_it_only_writes_images_and_never_changes_the_stack_or_services(self):
        for forbidden in ("aws_deploy.sh stack", "aws_deploy.sh serve", "aws_deploy.sh retrain", "aws_deploy.sh publish",
                          "cloudformation deploy", "power", "update-service"):
            self.assertNotIn(forbidden, self.text, forbidden)
        build = next(step for step in self.images["steps"] if str(step.get("uses", "")).endswith("/build-images"))
        self.assertEqual(build["with"]["environment"], "dev")            # the shared action runs aws_deploy.sh images

    def test_it_uses_the_short_lived_role_only(self):
        self.assertEqual(self.images["permissions"]["id-token"], "write")
        self.assertNotIn("secrets.AWS", self.text)


class AwsWorkflowsStayManualTests(unittest.TestCase):
    def test_high_impact_operations_are_still_manual(self):
        callable_by_release = {"deploy", "model-release", "demo", "monitor"}     # also reusable by the release buttons
        for name in (
            "deploy", "pipeline", "model-release", "demo", "monitor", "performance", "power", "teardown", "collect-results",
            "release-1-train", "release-2-serve", "release-3-demo",
        ):
            expected = ["workflow_call", "workflow_dispatch"] if name in callable_by_release else ["workflow_dispatch"]
            self.assertEqual(sorted(load(f"{name}.yml")["on"]), expected, name)

    def test_every_workflow_keeps_a_manual_option(self):
        for path in WORKFLOWS.glob("*.yml"):
            self.assertIn("workflow_dispatch", load(path.name)["on"], path.name)


class WorkflowOrganizationTests(unittest.TestCase):
    EXPECTED_NAMES = {
        "tests.yml": "1 CI · tests",
        "deploy.yml": "2 Env · deploy",
        "power.yml": "2 Env · power and verify",
        "teardown.yml": "2 Env · teardown",
        "pipeline.yml": "3 Model · pipeline",
        "model-release.yml": "3 Model · release",
        "collect-results.yml": "3 Model · collect-results",
        "demo.yml": "4 Ops · demo",
        "monitor.yml": "4 Ops · monitor",
        "performance.yml": "4 Ops · performance",
        "release-1-train.yml": "5 Release · 1 build and train",
        "release-2-serve.yml": "5 Release · 2 approve and serve",
        "release-3-demo.yml": "5 Release · 3 demo and monitor",
    }

    def test_sidebar_names_keep_the_lifecycle_groups_without_renaming_files(self):
        self.assertEqual(set(self.EXPECTED_NAMES), {path.name for path in WORKFLOWS.glob("*.yml")})
        for filename, expected in self.EXPECTED_NAMES.items():
            self.assertEqual(load(filename)["name"], expected, filename)

    def test_every_external_action_is_pinned_to_a_full_commit_sha(self):
        files = list(WORKFLOWS.glob("*.yml")) + list((ROOT / ".github" / "actions").glob("*/action.yml"))
        for path in files:
            document = yaml.safe_load(path.read_text(encoding="utf-8"))
            steps = [
                step
                for job in document.get("jobs", {}).values()
                for step in job.get("steps", [])
            ] if "jobs" in document else document["runs"]["steps"]
            for step in steps:
                action = step.get("uses", "")
                if action.startswith("./.github/actions/"):
                    continue
                if action:
                    self.assertRegex(action, r"^[^@]+@[0-9a-f]{40}$", f"{path}: {action}")

    def test_workflows_delegate_aws_role_resolution_and_assumption(self):
        for path in WORKFLOWS.glob("*.yml"):
            document = load(path.name)
            for job in document.get("jobs", {}).values():
                for step in job.get("steps", []):
                    self.assertNotIn("role-to-assume", step.get("with") or {}, path.name)
                    self.assertNotIn("github-deploy-", step.get("run") or "", path.name)
                    self.assertFalse(
                        step.get("uses", "").startswith("aws-actions/configure-aws-credentials@"),
                        path.name,
                    )

        target = yaml.safe_load((ROOT / ".github" / "actions" / "aws-target" / "action.yml").read_text(encoding="utf-8"))
        credential_steps = [
            step for step in target["runs"]["steps"]
            if step.get("uses", "").startswith("aws-actions/configure-aws-credentials@")
        ]
        self.assertEqual(len(credential_steps), 1)
        self.assertEqual(credential_steps[0]["with"]["role-to-assume"], "${{ steps.resolve.outputs.role }}")

    def test_every_aws_workflow_uses_the_shared_environment_action(self):
        names = (
            "collect-results.yml", "demo.yml", "deploy.yml", "model-release.yml", "monitor.yml",
            "performance.yml", "pipeline.yml", "power.yml", "teardown.yml",
        )
        for name in names:
            workflow = load(name)
            setup = next(
                step for job in workflow["jobs"].values() for step in job.get("steps", [])
                if step.get("uses") == "./.github/actions/aws-environment"
            )
            self.assertEqual(set(setup["with"]), {
                "environment", "region", "default-region", "account-id", "role-arn", "requirements-file",
            }, name)
            self.assertEqual(setup.get("id"), "target", name)

    def test_images_workflow_installs_python_only_when_registry_exists(self):
        workflow = load("tests.yml")
        steps = workflow["jobs"]["prebuild-images"]["steps"]
        python_setup = next(step for step in steps if step.get("uses") == "./.github/actions/python-tools")
        self.assertEqual(python_setup["if"], "steps.stack.outputs.exists == 'true'")

    def test_shared_environment_action_composes_target_and_python_setup(self):
        action = yaml.safe_load(
            (ROOT / ".github" / "actions" / "aws-environment" / "action.yml").read_text(encoding="utf-8")
        )
        self.assertEqual(
            [step["uses"] for step in action["runs"]["steps"]],
            ["./.github/actions/aws-target", "./.github/actions/python-tools"],
        )
        self.assertEqual(action["outputs"]["region"]["value"], "${{ steps.target.outputs.region }}")
        self.assertEqual(action["outputs"]["role"]["value"], "${{ steps.target.outputs.role }}")

    def test_local_composites_are_expanded_for_behavior_assertions(self):
        steps = workflow_steps("deploy.yml", "deploy")
        python_install = next(
            step for step in steps
            if "pip install --require-hashes" in step.get("run", "")
        )
        self.assertEqual(python_install["env"]["REQUIREMENTS_FILE"], "requirements/training.txt")


class DeployScriptTests(unittest.TestCase):
    SCRIPT = (ROOT / "scripts" / "aws_deploy.sh").read_text(encoding="utf-8")

    def function(self, name):
        start = self.SCRIPT.index(f"{name}() {{")
        return self.SCRIPT[start:self.SCRIPT.index("\n}\n", start)]

    def test_retrain_copies_the_data_switches_mlflow_on_and_does_not_wait(self):
        body = self.function("cmd_retrain")
        self.assertLess(body.index("cmd_fetch_data"), body.index("require-on"))
        self.assertLess(body.index("require-on"), body.index("cmd_pipeline"))
        self.assertIn("DATA_SOURCE=physionet", body)
        self.assertIn("WAIT=0", body)

    def test_the_new_commands_are_reachable(self):
        for command in ("plan) cmd_plan", "record-state) cmd_record_state", "retrain) cmd_retrain"):
            self.assertIn(command, self.SCRIPT)

    def test_the_plan_passes_the_manual_options_through(self):
        body = self.function("cmd_plan")
        for option in ("--mode", "--retrain", "--dry-run", "--head"):
            self.assertIn(option, body)

    def test_a_forced_prepare_reaches_the_pipeline_input(self):
        self.assertIn('"force": "%s"', self.SCRIPT)
        template = (ROOT / "infra" / "cloudformation" / "pipeline-ecs.yaml").read_text(encoding="utf-8")
        self.assertIn("HP_force", template)


if __name__ == "__main__":
    unittest.main()
