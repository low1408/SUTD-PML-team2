"""The overview shows what the pipeline is doing; the release check picks the run to release. Fake Step Functions, no AWS."""

import json
import sys
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import aws_pipeline_status as ps  # noqa: E402
import aws_run_overview as ov  # noqa: E402

NOW = datetime(2026, 11, 29, 9, 0, tzinfo=UTC)


def run(name, status="RUNNING", step="Train", waiting=False, hours_ago=3):
    return {"name": name, "status": status, "step": step, "waiting": waiting, "started": NOW - timedelta(hours=hours_ago)}


class FakeStepFunctions:
    def __init__(self, runs):
        self.runs = {r["name"]: r for r in runs}
        self.stopped = []

    def list_executions(self, stateMachineArn, maxResults=None, statusFilter=None):
        items = [{"name": r["name"], "executionArn": f"arn:{r['name']}", "status": r["status"], "startDate": r["started"]}
                 for r in self.runs.values() if statusFilter is None or r["status"] == statusFilter]
        return {"executions": items[:maxResults]}

    def get_execution_history(self, executionArn, reverseOrder=False, maxResults=50):
        r = self.runs[executionArn.removeprefix("arn:")]
        events = [{"type": "TaskStateEntered", "stateEnteredEventDetails": {"name": r["step"]}}]
        if r["waiting"]:
            params = {"MessageAttributes": {"token": {"StringValue": f"token-{r['name']}"}}}
            events.insert(0, {"type": "TaskScheduled", "taskScheduledEventDetails": {
                "resource": "publish.waitForTaskToken", "parameters": json.dumps(params)}})
        return {"events": events}

    def stop_execution(self, executionArn, error, cause):
        self.stopped.append(executionArn)


class DiagramTests(unittest.TestCase):
    def test_every_pipeline_state_belongs_to_a_stage(self):
        self.assertEqual([ov.stage_of(s) for s in ("PrepareData", "Tune", "Train", "WaitForApproval", "EvaluateAndPublish")],
                         [0, 1, 2, 3, 4])
        self.assertEqual(ov.stage_of("TuneFailedOnDemand"), 1)         # the on-demand retry is still the Tune stage
        self.assertEqual(ov.stage_of("RegisterTaskDefinition"), 0)     # set-up states count as the first stage

    def test_a_running_run_shows_done_current_and_coming_stages(self):
        text = ov.diagram("RUNNING", "Train")
        self.assertIn("class A,B done", text)
        self.assertIn("class C now", text)
        self.assertIn("class D,E,F todo", text)

    def test_a_succeeded_run_is_all_done_and_a_failed_one_marks_its_stage(self):
        done = ov.diagram("SUCCEEDED", "")
        self.assertIn("class A,B,C,D,E,F done", done)
        self.assertNotIn("now", done.split("classDef")[-1])
        failed = ov.diagram("FAILED", "Tune")
        self.assertIn("class A done", failed)
        self.assertIn("class B bad", failed)

    def test_the_diagram_is_a_mermaid_block(self):
        text = ov.diagram("RUNNING", "Tune")
        self.assertTrue(text.startswith("```mermaid\nflowchart LR"))
        self.assertTrue(text.endswith("```"))


class OverviewTests(unittest.TestCase):
    def test_it_lists_the_runs_and_says_what_to_do_for_the_one_waiting(self):
        sfn = FakeStepFunctions([run("run-new", step="WaitForApproval", waiting=True, hours_ago=1), run("run-old", "SUCCEEDED", "", hours_ago=9)])
        text = ov.overview(sfn, "machine", now=NOW)
        self.assertIn("`run-new` | RUNNING | WaitForApproval", text)
        self.assertIn("`run-old` | SUCCEEDED", text)
        self.assertIn("It is waiting for you", text)
        self.assertIn("run id `run-new`", text)

    def test_two_waiting_runs_are_called_out(self):
        sfn = FakeStepFunctions([run("run-a", step="WaitForApproval", waiting=True), run("run-b", step="WaitForApproval", waiting=True, hours_ago=2)])
        text = ov.overview(sfn, "machine", now=NOW)
        self.assertIn("2 runs are waiting for approval", text)
        self.assertIn("`run-a`", text)
        self.assertIn("`run-b`", text)

    def test_a_running_training_run_says_nothing_to_do(self):
        text = ov.overview(FakeStepFunctions([run("run-1", step="Tune")]), "machine", now=NOW)
        self.assertIn("Nothing to do", text)

    def test_a_named_run_is_shown_instead_of_the_newest(self):
        sfn = FakeStepFunctions([run("run-new", step="Tune", hours_ago=1), run("run-old", step="WaitForApproval", waiting=True, hours_ago=8)])
        text = ov.overview(sfn, "machine", "run-old", now=NOW)
        self.assertIn("#### Run `run-old`", text)
        self.assertNotIn("(the newest)", text)

    def test_no_runs_says_how_to_start_one(self):
        self.assertIn("No run exists yet", ov.overview(FakeStepFunctions([]), "machine", now=NOW))


class ResolveTests(unittest.TestCase):
    def test_exactly_one_waiting_run_is_the_one(self):
        sfn = FakeStepFunctions([run("run-a", step="WaitForApproval", waiting=True), run("run-busy", step="Tune")])
        name, listing = ov.resolve(sfn, "machine")
        self.assertEqual(name, "run-a")
        self.assertIn("run-a", listing)

    def test_several_waiting_runs_need_a_name_and_the_error_lists_them(self):
        sfn = FakeStepFunctions([run("run-a", step="WaitForApproval", waiting=True), run("run-b", step="WaitForApproval", waiting=True)])
        with self.assertRaisesRegex(ValueError, r"(?s)2 runs are waiting.*run-a.*run-b"):
            ov.resolve(sfn, "machine")
        self.assertEqual(ov.resolve(sfn, "machine", "run-b")[0], "run-b")

    def test_a_run_that_is_not_waiting_is_refused_with_the_ones_that_are(self):
        sfn = FakeStepFunctions([run("run-a", step="WaitForApproval", waiting=True), run("run-busy", step="Tune")])
        with self.assertRaisesRegex(ValueError, "run-busy is not waiting.*run-a"):
            ov.resolve(sfn, "machine", "run-busy")

    def test_nothing_waiting_says_what_the_latest_run_is_doing(self):
        sfn = FakeStepFunctions([run("run-busy", step="Tune")])
        with self.assertRaisesRegex(ValueError, "no pipeline execution is waiting.*run-busy is RUNNING in step Tune"):
            ov.resolve(sfn, "machine")


class StopNamedRunTests(unittest.TestCase):
    def test_the_named_run_is_stopped_not_the_newest(self):
        sfn = FakeStepFunctions([run("run-new", step="Tune", hours_ago=1), run("run-old", step="WaitForApproval", waiting=True, hours_ago=8)])
        lines = []
        self.assertEqual(ps.stop(sfn, "machine", out=lines.append, name="run-old"), 0)
        self.assertEqual(sfn.stopped, ["arn:run-old"])

    def test_an_unknown_name_stops_nothing(self):
        sfn = FakeStepFunctions([run("run-new", step="Tune")])
        lines = []
        self.assertEqual(ps.stop(sfn, "machine", out=lines.append, name="nope"), 1)
        self.assertEqual(sfn.stopped, [])
        self.assertIn("no running run is called nope", lines[0])



class PipelineRunTagTests(unittest.TestCase):
    def test_the_model_version_is_tagged_with_the_run_that_trained_it(self):
        import os
        from unittest import mock

        from sepsis_warning.lifecycle.registry import pipeline_run_tags

        with mock.patch.dict(os.environ, {"SEPSIS_PIPELINE_RUN": "9ded0b85-79a4"}):
            self.assertEqual(pipeline_run_tags(), {"pipeline_run": "9ded0b85-79a4"})
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("SEPSIS_PIPELINE_RUN", None)
            self.assertEqual(pipeline_run_tags(), {})         # a local run has no pipeline run

    def test_the_cloud_entry_point_passes_the_run_id_on(self):
        import json
        import os
        import tempfile
        from unittest import mock

        from sepsis_warning.adapters.aws.sagemaker_train import build_args

        with tempfile.TemporaryDirectory() as temp, mock.patch.dict(os.environ, {}, clear=False):
            root = Path(temp)
            (root / "input" / "config").mkdir(parents=True)
            (root / "input" / "data" / "data" / "training_setA").mkdir(parents=True)
            (root / "input" / "config" / "hyperparameters.json").write_text(json.dumps({"run_id": "run-42"}), encoding="utf-8")
            os.environ.pop("SEPSIS_PIPELINE_RUN", None)
            build_args(root)
            self.assertEqual(os.environ["SEPSIS_PIPELINE_RUN"], "run-42")
            os.environ.pop("SEPSIS_PIPELINE_RUN", None)


if __name__ == "__main__":
    unittest.main()
