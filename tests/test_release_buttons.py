"""The three release buttons only chain existing workflows, in order, with no long waits and no shared lock."""

import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
BUTTONS = ("release-1-train.yml", "release-2-serve.yml", "release-3-demo.yml")


def load(name: str) -> dict:
    document = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    document["on"] = document.pop(True, document.get("on"))
    return document


def calls(name: str) -> dict:
    return {job_id: job for job_id, job in load(name)["jobs"].items() if "uses" in job}


class ReusableWorkflowTests(unittest.TestCase):
    def test_every_called_workflow_declares_the_inputs_it_is_given(self):
        for button in BUTTONS:
            for job_id, job in calls(button).items():
                target = job["uses"].removeprefix("./.github/workflows/")
                declared = load(target)["on"]["workflow_call"]["inputs"]
                self.assertTrue(set(job.get("with", {})) <= set(declared), f"{button}/{job_id} passes an input {target} does not declare")

    def test_the_call_inputs_match_the_manual_start_inputs_and_defaults(self):
        for name in ("deploy.yml", "model-release.yml", "demo.yml", "monitor.yml"):
            triggers = load(name)["on"]
            manual, called = triggers["workflow_dispatch"]["inputs"], triggers["workflow_call"]["inputs"]
            self.assertEqual(set(called), set(manual), f"{name}: the two trigger blocks list different inputs")
            for key, spec in called.items():
                self.assertEqual(str(spec["default"]), str(manual[key].get("default", "")), f"{name}.{key}: default differs")
                self.assertEqual(spec["type"] == "boolean", manual[key].get("type") == "boolean", f"{name}.{key}: type differs")

    def test_a_choice_input_is_a_string_in_the_call_block(self):
        for name in ("deploy.yml", "model-release.yml", "demo.yml", "monitor.yml"):
            for key, spec in load(name)["on"]["workflow_call"]["inputs"].items():
                self.assertIn(spec["type"], ("string", "boolean"), f"{name}.{key}")


class ButtonShapeTests(unittest.TestCase):
    def test_the_buttons_are_manual_set_no_lock_and_can_log_in(self):
        for button in BUTTONS:
            document = load(button)
            self.assertEqual(list(document["on"]), ["workflow_dispatch"], button)
            self.assertNotIn("concurrency", document, f"{button}: a lock here would deadlock the called workflows")
            for job_id, job in document["jobs"].items():
                self.assertNotIn("concurrency", job, f"{button}/{job_id}")
            self.assertEqual(document["permissions"]["id-token"], "write", button)
            self.assertEqual(document["permissions"]["contents"], "read", button)

    def test_the_button_names_are_the_ones_the_docs_use(self):
        for button, name in zip(BUTTONS, ("1 build and train", "2 approve and serve", "3 demo and monitor"), strict=True):
            self.assertEqual(load(button)["name"], f"5 Release · {name}")

    def test_every_button_ends_with_a_summary_that_always_runs(self):
        for button in BUTTONS:
            nxt = load(button)["jobs"]["next"]
            self.assertEqual(nxt["if"], "always()", button)
            self.assertEqual(set(nxt["needs"]) if isinstance(nxt["needs"], list) else {nxt["needs"]},
                             set(load(button)["jobs"]) - {"next"}, f"{button}: the summary must wait for every job")

    def test_button_1_only_deploys_and_never_follows_the_training(self):
        document = load("release-1-train.yml")
        self.assertEqual(set(document["jobs"]) - {"next"}, {"deploy"})
        job = document["jobs"]["deploy"]
        self.assertEqual(job["uses"], "./.github/workflows/deploy.yml")
        self.assertEqual(job["with"]["mode"], "auto")
        self.assertEqual(document["on"]["workflow_dispatch"]["inputs"]["retrain"]["default"], "yes")

    def test_button_2_runs_promote_approve_wait_serve_in_that_order(self):
        jobs = load("release-2-serve.yml")["jobs"]
        chain = [("promote", None), ("approve", "promote"), ("publish", "approve"), ("serve", "publish")]
        for job_id, needs in chain:
            self.assertEqual(jobs[job_id].get("needs"), needs, job_id)
        self.assertEqual(jobs["promote"]["with"]["operation"], "promote")
        self.assertEqual(jobs["approve"]["with"]["operation"], "answer approval")
        self.assertEqual(jobs["approve"]["with"]["decision"], "approve")      # a rejection stays a manual model-release run
        self.assertEqual(jobs["serve"]["with"]["retrain"], "no")              # serving can never start a new training
        self.assertEqual(jobs["serve"]["with"]["mode"], "auto")
        self.assertEqual(load("release-2-serve.yml")["on"]["workflow_dispatch"]["inputs"]["model_version"]["required"], True)

    def test_the_wait_job_follows_only_the_minutes_after_the_approval_and_logs_in_itself(self):
        wait = load("release-2-serve.yml")["jobs"]["publish"]
        self.assertLessEqual(wait["timeout-minutes"], 55)             # under the one hour an AWS login lasts
        uses = [str(step.get("uses", "")) for step in wait["steps"]]
        self.assertIn("./.github/actions/aws-environment", uses)
        script = " ".join(step.get("run", "") for step in wait["steps"])
        self.assertIn("aws_pipeline_status.py wait", script)
        minutes = float(re.search(r"--timeout-minutes (\d+)", script).group(1))
        self.assertLess(minutes, wait["timeout-minutes"])

    def test_button_3_waits_for_the_log_delivery_before_the_report(self):
        jobs = load("release-3-demo.yml")["jobs"]
        for job_id, needs in (("reference", "traffic"), ("settle", "reference"), ("report", "settle")):
            self.assertEqual(jobs[job_id]["needs"], needs, job_id)
        self.assertEqual(jobs["traffic"]["with"]["mode"], "traffic")
        self.assertEqual(jobs["reference"]["with"]["action"], "reference")
        self.assertEqual(jobs["report"]["with"]["action"], "report")
        pause = int(re.search(r"sleep (\d+)", jobs["settle"]["steps"][0]["run"]).group(1))
        text = (ROOT / "infra" / "cloudformation" / "observability.yaml").read_text(encoding="utf-8")
        interval = int(re.search(r"IntervalInSeconds:\s*(\d+)", text).group(1))
        self.assertGreater(pause, interval, "the pause must be longer than Firehose's buffer")


if __name__ == "__main__":
    unittest.main()
