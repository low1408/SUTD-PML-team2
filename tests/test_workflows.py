"""The four workflows: what is where, what is shared, and that the diagrams match the jobs."""

import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
ARCHIVE = ROOT / ".github" / "workflows-archive"
ACTIONS = ROOT / ".github" / "actions"
SCRIPT = (ROOT / "scripts" / "aws_deploy.sh").read_text(encoding="utf-8")
sys.path.insert(0, str(ROOT / "scripts"))

import render_stages  # noqa: E402

FORMS = {"2-env-lifecycle.yml": ("env", "action"), "3-train-and-release.yml": ("model", "step"), "4-demo-and-monitor.yml": ("ops", "step")}
# The diagram stage ids of workflow 2's deploy are the job ids without the "deploy-" prefix.
JOB_OF_STAGE = {("env", "plan"): "deploy-plan", ("env", "stack"): "deploy-stack", ("env", "serve"): "deploy-serve"}


def load(name: str) -> dict:
    document = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    document["on"] = document.pop(True, document.get("on"))
    return document


def function(name: str) -> str:
    start = SCRIPT.index(f"{name}() {{")
    return SCRIPT[start:SCRIPT.index("\n}\n", start) + 3]


def steps_of(document: dict):
    for job in document.get("jobs", {}).values():
        yield from job.get("steps", [])


class LayoutTests(unittest.TestCase):
    def test_exactly_four_workflows_run_and_the_old_ones_are_kept_in_the_archive(self):
        self.assertEqual(sorted(p.name for p in WORKFLOWS.glob("*.yml")),
                         ["1-ci-build.yml", "2-env-lifecycle.yml", "3-train-and-release.yml", "4-demo-and-monitor.yml"])
        archived = sorted(p.name for p in ARCHIVE.glob("*.yml"))
        self.assertEqual(len(archived), 13)
        self.assertIn("deploy.yml", archived)
        self.assertEqual(list(WORKFLOWS.glob("*/")), [])           # GitHub only reads files directly in the folder

    def test_every_manual_form_has_a_run_name_and_a_what_to_do_choice(self):
        for name, (_, field) in FORMS.items():
            document = load(name)
            self.assertIn("run-name", document, name)
            self.assertEqual(document["on"]["workflow_dispatch"]["inputs"][field]["type"], "choice", name)
            self.assertLessEqual(len(document["on"]["workflow_dispatch"]["inputs"]), 25, name)       # GitHub's limit

    def test_every_field_says_which_choice_it_belongs_to(self):
        for name in FORMS:
            for key, spec in load(name)["on"]["workflow_dispatch"]["inputs"].items():
                self.assertTrue(spec.get("description"), f"{name}.{key} needs a description (it is the label in the form)")
                if key not in ("environment", "region", "action", "step"):
                    self.assertTrue(spec["description"].startswith("["), f"{name}.{key}: start the label with the choices it is for")

    def test_the_first_job_draws_the_stages_and_the_last_says_what_happened(self):
        for name in FORMS:
            jobs = load(name)["jobs"]
            self.assertIn("overview", jobs, name)
            self.assertNotIn("aws-environment", str(jobs["overview"]), name)                      # no AWS, so it is instant
            summary = jobs["summary"]
            self.assertEqual(summary["if"], "always()", name)
            self.assertEqual(set(summary["needs"]), set(jobs) - {"summary"}, f"{name}: the summary must wait for every job")


class DiagramMatchesJobsTests(unittest.TestCase):
    def test_every_choice_in_the_forms_has_a_diagram_and_every_diagram_stage_is_a_job(self):
        for name, (flow, field) in FORMS.items():
            document = load(name)
            for choice in document["on"]["workflow_dispatch"]["inputs"][field]["options"]:
                for stage, _ in render_stages.stages(flow, choice):
                    job = JOB_OF_STAGE.get((flow, stage), stage)
                    self.assertIn(job, document["jobs"], f"{name}: choice {choice}, stage {stage}")

    def test_no_diagram_exists_for_a_choice_the_form_does_not_offer(self):
        offered = {(flow, choice) for name, (flow, field) in FORMS.items()
                   for choice in load(name)["on"]["workflow_dispatch"]["inputs"][field]["options"]}
        self.assertEqual(set(render_stages.FLOWS), offered)


class SharedPiecesTests(unittest.TestCase):
    def test_no_workflow_runs_the_images_command_inline(self):
        for name in FORMS | {"1-ci-build.yml": None}:
            for step in steps_of(load(name)):
                self.assertNotIn("aws_deploy.sh images", step.get("run", ""), f"{name}: use ./.github/actions/build-images")

    def test_the_build_images_action_runs_the_command_with_the_commit_tag(self):
        action = yaml.safe_load((ACTIONS / "build-images" / "action.yml").read_text(encoding="utf-8"))
        (step,) = action["runs"]["steps"]
        self.assertEqual(step["run"], "bash scripts/aws_deploy.sh images")
        self.assertEqual(step["env"]["TAG"], "${{ inputs.tag || github.sha }}")

    def test_serving_a_model_is_one_shared_action(self):
        action = yaml.safe_load((ACTIONS / "serve-model" / "action.yml").read_text(encoding="utf-8"))
        text = " ".join(step["run"] for step in action["runs"]["steps"])
        self.assertIn("aws_deploy.sh publish", text)
        self.assertIn("aws_deploy.sh serve", text)
        self.assertIn("aws_deploy.sh check-served", text)   # asks the live API for its bundle hash (retrying while the model loads)
        for name in ("2-env-lifecycle.yml", "3-train-and-release.yml"):
            uses = [str(step.get("uses", "")) for step in steps_of(load(name))]
            self.assertIn("./.github/actions/serve-model", uses, name)
            for step in steps_of(load(name)):
                self.assertNotIn("aws_deploy.sh publish", step.get("run", ""), name)
                self.assertNotIn("aws_deploy.sh serve", step.get("run", ""), name)

    def test_the_workflows_that_need_images_use_the_shared_action(self):
        for name in ("1-ci-build.yml", "2-env-lifecycle.yml", "3-train-and-release.yml", "4-demo-and-monitor.yml"):
            uses = [str(step.get("uses", "")) for step in steps_of(load(name))]
            self.assertIn("./.github/actions/build-images", uses, name)

    def test_the_values_every_job_shares_are_set_once_at_the_top(self):
        for name in FORMS:
            top = load(name)["env"]
            self.assertEqual(top["ENVIRONMENT"], "${{ inputs.environment }}", name)
            self.assertIn("'prod'", top["CONFIRM_PROD"], name)
            for job_id, job in load(name)["jobs"].items():
                self.assertNotIn("env", job, f"{name}/{job_id}: job env repeats the workflow's")
                for step in job.get("steps", []):
                    env = step.get("env") or {}
                    self.assertNotEqual(env.get("ENVIRONMENT"), "${{ inputs.environment }}", f"{name}/{job_id}: {step.get('name')}")
                    self.assertNotEqual(env.get("AWS_REGION"), "${{ steps.target.outputs.region }}", f"{name}/{job_id}: {step.get('name')}")

    def test_an_aws_job_names_its_environment_so_staging_and_prod_wait_for_reviewers(self):
        for name in FORMS:
            for job_id, job in load(name)["jobs"].items():
                uses_aws = any(str(step.get("uses", "")) == "./.github/actions/aws-environment" for step in job.get("steps", []))
                if uses_aws:
                    self.assertEqual(job["environment"], "${{ inputs.environment }}", f"{name}/{job_id}")

    def test_a_status_call_does_not_wait_in_the_aws_queue_but_changes_do(self):
        for name in ("2-env-lifecycle.yml", "3-train-and-release.yml"):
            group = load(name)["concurrency"]["group"]
            self.assertIn("github.run_id", group, name)
            self.assertIn("aws-ops-${{ inputs.environment }}", group, name)
        self.assertEqual(load("4-demo-and-monitor.yml")["concurrency"]["group"], "aws-ops-${{ inputs.environment }}-lock")


class SmallFormsTests(unittest.TestCase):
    def test_no_form_has_more_than_seven_fields(self):
        for name in FORMS:
            inputs = load(name)["on"]["workflow_dispatch"]["inputs"]
            self.assertLessEqual(len(inputs), 7, f"{name}: {list(inputs)}")

    def test_every_field_is_used_by_the_workflow(self):
        for name in FORMS:
            text = (WORKFLOWS / name).read_text(encoding="utf-8")
            for field in load(name)["on"]["workflow_dispatch"]["inputs"]:
                self.assertIn(f"inputs.{field}", text, f"{name}: {field} is on the form but nothing reads it")

    def test_the_train_choices_map_to_the_two_switches(self):
        field = load("3-train-and-release.yml")["on"]["workflow_dispatch"]["inputs"]["train_options"]
        self.assertEqual(field["default"], "default")
        self.assertEqual(field["options"], ["default", "all models", "numpy models only", "optuna search",
                                            "all models with optuna search", "numpy models only with optuna search",
                                            "prepare data again", "all models and prepare data again",
                                            "numpy models only and prepare data again"])
        text = (WORKFLOWS / "3-train-and-release.yml").read_text(encoding="utf-8")
        self.assertIn('*"prepare data again"*) export FORCE_PREPARE=true', text)
        self.assertIn('"all models"*) export INCLUDE_NUMPY_MODELS=true', text)
        self.assertIn('"numpy models only"*) export INCLUDE_NUMPY_MODELS=only', text)
        self.assertIn('*"optuna search"*) export TUNE_SEARCH=optuna', text)

    def test_teardown_removes_nothing_without_the_typed_stack_name(self):
        text = (WORKFLOWS / "2-env-lifecycle.yml").read_text(encoding="utf-8")
        self.assertIn('"") scope="plan only"', text)
        self.assertNotIn("teardown_scope", text)


class ImageReuseTests(unittest.TestCase):
    def test_every_form_that_uses_images_switches_the_reuse_on_once_at_the_top(self):
        for name in FORMS:
            self.assertEqual(load(name)["env"].get("REUSE_IMAGES"), "yes", name)

    def test_a_job_that_logs_in_to_aws_fetches_the_history_to_compare_commits(self):
        for name in FORMS:
            for job_id, job in load(name)["jobs"].items():
                uses = [step.get("uses", "") for step in job.get("steps", [])]
                if not any(u.endswith("aws-environment") or u.endswith("aws-target") for u in uses):
                    continue
                checkout = next(step for step in job["steps"] if step.get("uses", "").startswith("actions/checkout"))
                self.assertEqual(checkout["with"].get("fetch-depth"), 0, f"{name} {job_id}")

    def test_the_script_picks_the_tag_before_any_command_that_uses_images(self):
        for command in ("images", "stack-and-images", "serve", "verify", "retrain", "promote-task", "approve-run"):
            self.assertRegex(SCRIPT, rf"(?s)images\|.*{command}.*\) resolve_image_tag")


class ReleaseSafetyTests(unittest.TestCase):
    def setUp(self):
        self.jobs = load("3-train-and-release.yml")["jobs"]

    def test_the_release_check_stops_before_anything_is_promoted(self):
        self.assertEqual(self.jobs["promote"]["needs"], "check")
        self.assertEqual(self.jobs["approve"]["needs"], ["check", "promote"])
        self.assertEqual(self.jobs["publish"]["needs"], ["check", "approve"])
        self.assertEqual(self.jobs["serve"]["needs"], "publish")
        resolve = next(s for s in self.jobs["check"]["steps"] if s.get("id") == "resolve")
        self.assertEqual(resolve["shell"], "bash")               # a failed resolve must fail the job, not just the pipe's last command
        self.assertIn("aws_run_overview.py resolve", resolve["run"])
        self.assertEqual(self.jobs["check"]["outputs"], {"run_id": "${{ steps.resolve.outputs.run_id }}"})

    def test_the_run_found_by_the_check_is_the_one_approved_and_followed(self):
        approve = next(s for s in self.jobs["approve"]["steps"] if s.get("name") == "Answer the pipeline approval")
        self.assertEqual(approve["env"]["EXECUTION"], "${{ needs.check.outputs.run_id }}")
        self.assertEqual(approve["env"]["DECISION"], "approve")
        wait = next(s for s in self.jobs["publish"]["steps"] if s.get("name", "").startswith("Wait for"))
        self.assertIn('--run-id "$RUN_ID"', wait["run"])
        self.assertEqual(wait["shell"], "bash")

    def test_the_look_alike_fields_are_checked_before_any_login(self):
        names = [s.get("name", "") for s in self.jobs["check"]["steps"]]
        self.assertLess(names.index("Check the fields"), names.index("Find the run that is waiting for approval"))
        uses = [str(s.get("uses", "")) for s in self.jobs["check"]["steps"]]
        first_login = uses.index("./.github/actions/aws-environment")
        self.assertLess(names.index("Check the fields"), first_login)
        text = next(s for s in self.jobs["check"]["steps"] if s.get("name") == "Check the fields")["run"]
        self.assertIn("is not a model version", text)
        self.assertIn("looks like a model version", text)

    def test_serving_after_a_release_cannot_start_a_training_and_a_rejection_is_its_own_step(self):
        self.assertEqual(self.jobs["serve"]["if"], "inputs.step == 'release'")
        self.assertEqual(next(s for s in self.jobs["reject"]["steps"] if "env" in s and "DECISION" in s["env"])["env"]["DECISION"], "reject")
        self.assertIn("RUN ID", next(s for s in self.jobs["stop"]["steps"] if s.get("name") == "Check that a run id was given")["run"])

    def test_only_the_collect_job_may_write_to_the_repository(self):
        for job_id, job in self.jobs.items():
            if job_id == "collect":
                self.assertEqual(job["permissions"]["contents"], "write")
            else:
                self.assertNotIn("permissions", job, job_id)


class StackAndImagesOrderTests(unittest.TestCase):
    def run_function(self, registries: str) -> list[str]:
        """Run cmd_stack_and_images with stubs; `registries` is what `output` returns for every repository output."""
        body = function("cmd_stack_and_images")
        script = 'output() { echo "$FAKE_OUTPUT"; }\ncmd_images() { echo images; }\ncmd_stack() { echo stack; }\n' + body + "\ncmd_stack_and_images\n"
        result = subprocess.run(["bash", "-c", script], env={**os.environ, "FAKE_OUTPUT": registries}, capture_output=True, text=True, check=True)
        return result.stdout.split()

    def test_images_come_first_when_the_registries_exist(self):
        self.assertEqual(self.run_function("123.dkr.ecr/x"), ["images", "stack"])

    def test_a_first_create_runs_stack_images_stack(self):
        self.assertEqual(self.run_function(""), ["stack", "images", "stack"])

    def test_the_deploy_workflow_uses_it_and_the_command_is_reachable(self):
        step = next(s for s in load("2-env-lifecycle.yml")["jobs"]["deploy-stack"]["steps"] if s.get("name") == "Images and stack")
        self.assertEqual(step["run"], "bash scripts/aws_deploy.sh stack-and-images")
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
        self.assertEqual(self.run_check({"data/physionet/combined.parquet", "data/physionet/splits.csv"}).returncode, 0)

    def test_it_stops_early_and_says_what_to_do_when_the_data_is_missing(self):
        result = self.run_check(set())
        self.assertEqual(result.returncode, 1)
        self.assertIn("combined.parquet splits.csv", result.stderr)
        self.assertRegex(result.stderr, r"workflow 3 with step train.*prepare")

    def test_a_half_prepared_folder_names_only_the_missing_file(self):
        self.assertIn("no splits.csv yet", self.run_check({"data/physionet/combined.parquet"}).stderr)

    def test_the_monitor_reference_command_runs_the_check_before_the_task(self):
        body = function("cmd_monitor_reference")
        self.assertLess(body.index("require_prepared_data"), body.index("aws_run_task.py"))
        self.assertTrue(re.search(r'require_prepared_data "\$bucket"', body))


class DemoAndMonitorOrderTests(unittest.TestCase):
    def setUp(self):
        self.jobs = load("4-demo-and-monitor.yml")["jobs"]

    def test_the_report_waits_for_the_log_delivery_after_the_traffic(self):
        pause = int(re.search(r"sleep (\d+)", self.jobs["settle"]["steps"][0]["run"]).group(1))
        text = (ROOT / "infra" / "cloudformation" / "observability.yaml").read_text(encoding="utf-8")
        interval = int(re.search(r"IntervalInSeconds:\s*(\d+)", text).group(1))
        self.assertGreater(pause, interval, "the pause must be longer than Firehose's buffer")
        self.assertEqual(self.jobs["settle"]["needs"], ["overview", "reference"])
        self.assertIn("needs.settle.result == 'success'", self.jobs["report"]["if"])           # in `all`, no report after a failed stage

    def test_the_demo_job_never_holds_artifacts_and_the_performance_job_has_a_bounded_load(self):
        for step in self.jobs["demo"]["steps"]:
            self.assertNotIn("upload-artifact", str(step.get("uses", "")))
        self.assertLessEqual(self.jobs["performance"]["timeout-minutes"], 30)


if __name__ == "__main__":
    unittest.main()
