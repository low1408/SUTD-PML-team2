"""Shared workflow pieces stay shared, and the deploy runs images before the stack update when the stack exists."""

import os
import re
import subprocess
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
ACTIONS = ROOT / ".github" / "actions"
SCRIPT = (ROOT / "scripts" / "aws_deploy.sh").read_text(encoding="utf-8")


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def function(name: str) -> str:
    start = SCRIPT.index(f"{name}() {{")
    return SCRIPT[start:SCRIPT.index("\n}\n", start) + 3]


def steps_of(document: dict):
    for job in document.get("jobs", {}).values():
        yield from job.get("steps", [])


class SharedActionTests(unittest.TestCase):
    def test_no_workflow_runs_the_images_command_inline(self):
        for path in WORKFLOWS.glob("*.yml"):
            for step in steps_of(load(path)):
                self.assertNotIn("aws_deploy.sh images", step.get("run", ""), f"{path.name}: use ./.github/actions/build-images")

    def test_the_build_images_action_runs_the_command_with_the_commit_tag(self):
        action = load(ACTIONS / "build-images" / "action.yml")
        (step,) = action["runs"]["steps"]
        self.assertEqual(step["run"], "bash scripts/aws_deploy.sh images")
        self.assertEqual(step["env"]["TAG"], "${{ inputs.tag || github.sha }}")
        self.assertEqual(action["inputs"]["environment"]["required"], True)

    def test_the_workflows_that_need_images_use_the_shared_action(self):
        for name in ("pipeline.yml", "monitor.yml", "model-release.yml", "deploy.yml", "tests.yml"):
            uses = [str(step.get("uses", "")) for step in steps_of(load(WORKFLOWS / name))]
            self.assertIn("./.github/actions/build-images", uses, name)

    def test_the_target_summary_is_written_once_by_the_target_action(self):
        text = (ACTIONS / "aws-target" / "action.yml").read_text(encoding="utf-8")
        self.assertIn("Summarize target", text)
        for path in WORKFLOWS.glob("*.yml"):
            names = [step.get("name", "") for step in steps_of(load(path))]
            self.assertNotIn("Summarize target", names, path.name)

    def test_steps_do_not_pass_what_the_job_or_the_credentials_action_already_provide(self):
        for path in WORKFLOWS.glob("*.yml"):
            for step in steps_of(load(path)):
                env = step.get("env") or {}
                self.assertNotEqual(env.get("AWS_REGION"), "${{ steps.target.outputs.region }}", f"{path.name}: {step.get('name')}")
                if path.name != "tests.yml":       # there the dev environment is a literal, not an input
                    self.assertNotEqual(env.get("ENVIRONMENT"), "${{ inputs.environment }}", f"{path.name}: {step.get('name')}")
                    self.assertNotIn("'prod' && 'yes'", str(env.get("CONFIRM_PROD", "")), f"{path.name}: {step.get('name')}")

    def test_the_job_carries_the_values_the_steps_share(self):
        deploy = load(WORKFLOWS / "deploy.yml")["jobs"]["deploy"]["env"]
        self.assertEqual(deploy["ENVIRONMENT"], "${{ inputs.environment }}")
        self.assertEqual(deploy["TAG"], "${{ github.sha }}")
        self.assertIn("'prod'", deploy["CONFIRM_PROD"])
        self.assertEqual(set(deploy), {"ENVIRONMENT", "CONFIRM_PROD", "TAG", "BUDGET_EMAIL", "ALERT_EMAIL"})


class StackAndImagesOrderTests(unittest.TestCase):
    def run_function(self, registries: str) -> list[str]:
        """Run cmd_stack_and_images with stubs; `registries` is what `output` returns for every repository output."""
        body = function("cmd_stack_and_images")
        script = (
            'output() { echo "$FAKE_OUTPUT"; }\ncmd_images() { echo images; }\ncmd_stack() { echo stack; }\n' + body + "\ncmd_stack_and_images\n"
        )
        result = subprocess.run(["bash", "-c", script], env={**os.environ, "FAKE_OUTPUT": registries}, capture_output=True,
                                text=True, check=True)
        return result.stdout.split()

    def test_images_come_first_when_the_registries_exist(self):
        self.assertEqual(self.run_function("123.dkr.ecr/x"), ["images", "stack"])

    def test_a_first_create_runs_stack_images_stack(self):
        self.assertEqual(self.run_function(""), ["stack", "images", "stack"])

    def test_the_deploy_workflow_uses_it_and_the_command_is_reachable(self):
        steps = {step.get("name"): step for step in steps_of(load(WORKFLOWS / "deploy.yml"))}
        self.assertEqual(steps["Stack and images"]["run"].strip(), "bash scripts/aws_deploy.sh stack-and-images")
        self.assertIn("stack-and-images) cmd_stack_and_images", SCRIPT)


class MonitorPreflightTests(unittest.TestCase):
    def run_check(self, existing: set[str]) -> subprocess.CompletedProcess:
        body = function("require_prepared_data")
        script = (
            'fail() { echo "FAIL: $*" >&2; exit 1; }\n'
            'aws() { local key; while [ $# -gt 0 ]; do [ "$1" = --key ] && key="$2"; shift; done; case " $EXISTING " in *" $key "*) return 0 ;; esac; return 1; }\n'
            + body + '\nrequire_prepared_data bkt physionet\n'
        )
        return subprocess.run(["bash", "-c", script], env={**os.environ, "EXISTING": " ".join(sorted(existing))}, capture_output=True, text=True)

    def test_it_passes_when_both_files_are_there(self):
        result = self.run_check({"data/physionet/combined.parquet", "data/physionet/splits.csv"})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_it_stops_early_and_says_what_to_do_when_the_data_is_missing(self):
        result = self.run_check(set())
        self.assertEqual(result.returncode, 1)
        self.assertIn("combined.parquet splits.csv", result.stderr)
        self.assertRegex(result.stderr, r"pipeline workflow.*prepare")

    def test_a_half_prepared_folder_names_only_the_missing_file(self):
        result = self.run_check({"data/physionet/combined.parquet"})
        self.assertIn("no splits.csv yet", result.stderr)

    def test_the_monitor_reference_command_runs_the_check_before_the_task(self):
        body = function("cmd_monitor_reference")
        self.assertLess(body.index("require_prepared_data"), body.index("aws_run_task.py"))
        self.assertTrue(re.search(r'require_prepared_data "\$bucket"', body))


if __name__ == "__main__":
    unittest.main()
