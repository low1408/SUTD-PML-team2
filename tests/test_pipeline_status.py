"""The pipeline workflow starts a run and ends; status and stop answer the questions that come up during a long run."""

import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

import yaml

from scripts import aws_pipeline_status as ps

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime.now(UTC)


class FakeStepFunctions:
    def __init__(self, executions, events=()):
        self.executions, self.events, self.stopped = executions, list(events), []

    def list_executions(self, stateMachineArn, maxResults):
        return {"executions": self.executions[:maxResults]}

    def get_execution_history(self, executionArn, reverseOrder=False, maxResults=50):
        return {"events": self.events}

    def stop_execution(self, executionArn, error, cause):
        self.stopped.append((executionArn, error))


class FakeEcs:
    def __init__(self, tasks=()):
        self.tasks = list(tasks)

    def list_tasks(self, cluster, desiredStatus):
        return {"taskArns": [t["taskArn"] for t in self.tasks]}

    def describe_tasks(self, cluster, tasks):
        return {"tasks": self.tasks}


def execution(state="RUNNING", started=NOW - timedelta(hours=1, minutes=5), stopped=None):
    item = {"name": "run-1", "executionArn": "arn:run-1", "status": state, "startDate": started}
    if stopped:
        item["stopDate"] = stopped
    return item


def tune_task():
    return {"taskArn": "arn:task/1", "taskDefinitionArn": "arn:aws:ecs:r:1:task-definition/sepsis-dev-training:7",
            "cpu": "4096", "memory": "16384", "startedAt": NOW - timedelta(minutes=50)}


class StatusTests(unittest.TestCase):
    def run_status(self, stepfunctions, ecs):
        out = []
        ps.status(stepfunctions, ecs, "machine", "cluster", out=out.append, now=NOW)
        return "\n".join(out)

    def test_a_running_run_shows_its_step_its_age_and_what_bills(self):
        text = self.run_status(
            FakeStepFunctions([execution()], events=[{"stateEnteredEventDetails": {"name": "Tune"}}]), FakeEcs([tune_task()]))
        self.assertIn("RUNNING, in step Tune", text)
        self.assertIn("running for 1h 05m", text)
        self.assertIn("4 vCPU, 16 GB", text)
        self.assertIn("what bills", text)

    def test_waiting_for_approval_says_what_to_do_next(self):
        text = self.run_status(
            FakeStepFunctions([execution()], events=[{"stateEnteredEventDetails": {"name": "WaitForApproval"}}]), FakeEcs())
        self.assertIn("step release", text)
        self.assertIn("Nothing is running on the training cluster", text)

    def test_a_failed_run_shows_the_reason(self):
        events = [{"taskFailedEventDetails": {"error": "States.TaskFailed", "cause": "exit code 1 in step Tune"}}]
        text = self.run_status(
            FakeStepFunctions([execution("FAILED", stopped=NOW)], events=events), FakeEcs())
        self.assertIn("FAILED", text)
        self.assertIn("exit code 1 in step Tune", text)

    def test_no_run_yet(self):
        self.assertIn("No pipeline run yet", self.run_status(FakeStepFunctions([]), FakeEcs()))


class StopTests(unittest.TestCase):
    def test_a_running_run_is_stopped(self):
        sf, out = FakeStepFunctions([execution()]), []
        ps.stop(sf, "machine", out=out.append)
        self.assertEqual(sf.stopped, [("arn:run-1", "StoppedByUser")])

    def test_nothing_is_stopped_when_nothing_runs(self):
        sf, out = FakeStepFunctions([execution("SUCCEEDED")]), []
        ps.stop(sf, "machine", out=out.append)
        self.assertEqual(sf.stopped, [])


class WorkflowTests(unittest.TestCase):
    """The model workflow starts a run and ends; status, stop-run and the release wait answer the questions of a long run."""

    def setUp(self):
        self.workflow = yaml.safe_load((ROOT / ".github" / "workflows" / "3-train-and-release.yml").read_text(encoding="utf-8"))
        self.jobs = self.workflow["jobs"]

    def test_the_run_is_started_and_not_followed_past_the_one_hour_login(self):
        train = self.jobs["train"]
        self.assertLessEqual(train["timeout-minutes"], 60)                   # one login covers the job
        self.assertEqual(self.jobs["publish"]["timeout-minutes"], 50)        # only the minutes after the approval are followed
        text = " ".join(step.get("run", "") for step in self.jobs["publish"]["steps"])
        self.assertIn("--timeout-minutes 40", text)

    def test_status_stop_and_the_other_steps_are_choices_of_one_form(self):
        options = self.workflow[True]["workflow_dispatch"]["inputs"]["step"]["options"]
        self.assertEqual(options, ["status", "train", "release", "reject", "stop-run", "collect-results"])
        self.assertIn("aws_run_overview.py overview", " ".join(s.get("run", "") for s in self.jobs["situation"]["steps"]))

    def test_stop_needs_a_run_id_and_passes_it_on(self):
        steps = self.jobs["stop"]["steps"]
        text = " ".join(step.get("run", "") for step in steps)
        self.assertIn("Enter the pipeline RUN ID", text)
        self.assertIn('stop --stack "sepsis-$ENVIRONMENT" --region "$AWS_REGION" --run-id "$RUN_ID"', text)

    def test_every_step_that_pipes_into_tee_fails_when_the_command_before_it_fails(self):
        for name in ("2-env-lifecycle.yml", "3-train-and-release.yml"):
            workflow = yaml.safe_load((ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8"))
            for job_id, job in workflow["jobs"].items():
                for step in job.get("steps", []):
                    if "| tee" in step.get("run", "") and "diagnose" not in step["run"]:
                        self.assertEqual(step.get("shell"), "bash", f"{name}/{job_id}: {step.get('name')} needs shell: bash (pipefail)")


if __name__ == "__main__":
    unittest.main()


class WaitTests(unittest.TestCase):
    """The release workflow follows the run for minutes after the approval; it never follows the hours of training."""

    def run_wait(self, states, **options):
        """`states`: the status of the run on each poll. Returns (exit code, printed lines, polls made)."""
        lines, polls = [], []

        class Flow(FakeStepFunctions):
            def list_executions(self, stateMachineArn, maxResults):
                state = states[min(len(polls), len(states) - 1)]
                polls.append(state)
                return {"executions": [execution(state)]}

        flow = Flow([], events=[{"stateEnteredEventDetails": {"name": "EvaluateAndPublish"}}])
        ticks = iter(range(0, 100000, 60))
        code = ps.wait(flow, "machine", out=lines.append, sleep=lambda _: None, clock=lambda: next(ticks), **options)
        return code, lines, polls

    def test_it_returns_zero_only_when_the_run_succeeded(self):
        code, lines, _ = self.run_wait(["RUNNING", "RUNNING", "SUCCEEDED"])
        self.assertEqual(code, 0)
        self.assertIn("run run-1: RUNNING EvaluateAndPublish", lines[0])
        self.assertEqual(lines[-1], "run run-1: SUCCEEDED")

    def test_a_failed_or_stopped_run_ends_with_one(self):
        for state in ("FAILED", "TIMED_OUT", "ABORTED"):
            code, lines, _ = self.run_wait(["RUNNING", state])
            self.assertEqual(code, 1, state)
            self.assertIn(f"run run-1: {state}", lines)

    def test_it_gives_up_when_the_time_is_up_and_says_how_to_look(self):
        code, lines, polls = self.run_wait(["RUNNING"], timeout_minutes=5)
        self.assertEqual(code, 1)
        self.assertIn("still RUNNING EvaluateAndPublish after 5 minutes", lines[-1])
        self.assertLess(len(polls), 20)           # it stops, it does not poll forever

    def test_no_run_at_all_is_a_failure(self):
        lines = []
        code = ps.wait(FakeStepFunctions([]), "machine", out=lines.append, sleep=lambda _: None)
        self.assertEqual((code, lines), (1, ["FAIL: no pipeline run exists"]))


class WaitNamedRunTests(unittest.TestCase):
    def test_it_follows_the_named_run_not_the_newest(self):
        class Flow(FakeStepFunctions):
            def list_executions(self, stateMachineArn, maxResults):
                return {"executions": [
                    {"name": "run-new", "executionArn": "arn:new", "status": "RUNNING", "startDate": NOW},
                    {"name": "run-old", "executionArn": "arn:old", "status": "SUCCEEDED", "startDate": NOW - timedelta(hours=5)}]}

        lines = []
        code = ps.wait(Flow([]), "machine", out=lines.append, sleep=lambda _: None, name="run-old")
        self.assertEqual(code, 0)
        self.assertEqual(lines[-1], "run run-old: SUCCEEDED")

    def test_an_unknown_name_fails_at_once(self):
        lines = []
        self.assertEqual(ps.wait(FakeStepFunctions([execution()]), "machine", out=lines.append, sleep=lambda _: None, name="nope"), 1)
        self.assertEqual(lines, ["FAIL: no pipeline run nope"])
