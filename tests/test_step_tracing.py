"""Pipeline steps on ECS open one MLflow trace span each, with names and settings only, and tracing never breaks a step."""

import contextlib
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")

from sepsis_warning.adapters.aws import sagemaker_train as st
from sepsis_warning.lifecycle import tracing

HAVE_MLFLOW = importlib.util.find_spec("mlflow") is not None


class StepSpanSwitchTests(unittest.TestCase):
    def test_no_tracking_address_or_the_switch_off_means_no_span(self):
        for params in ({"mode": "tune"}, {"mode": "tune", "mlflow_tracking_uri": ""},
                       {"mode": "tune", "mlflow_tracking_uri": "http://mlflow.sepsis-dev.local:5000", "tracing": "false"}):
            self.assertIsInstance(st._step_span(params, "tune"), contextlib.nullcontext)   # noqa: SLF001

    def test_the_trace_inputs_are_an_allow_list_of_names_and_settings(self):
        self.assertFalse({"mlflow_tracking_uri", "publish_bucket", "reviewed_by", "model_uri", "model_version"} & set(st.TRACE_INPUTS))
        self.assertTrue({"mode", "run_id", "trials", "search", "include_numpy_models"} <= set(st.TRACE_INPUTS))


@unittest.skipUnless(HAVE_MLFLOW, "needs the tracking extra")
class StepSpanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.uri = f"sqlite:///{self.root / 'mlflow.db'}"
        self.saved = os.environ.copy()
        os.environ.pop("MLFLOW_EXPERIMENT_NAME", None)

    def tearDown(self):
        tracing._ENABLED = False  # pylint: disable=protected-access
        os.environ.clear()
        os.environ.update(self.saved)
        self.temp.cleanup()

    def test_a_step_becomes_a_trace_with_only_allow_listed_inputs(self):
        import mlflow

        params = {"mode": "tune", "run_id": "run-1", "trials": "6", "search": "optuna", "include_numpy_models": "only",
                  "mlflow_tracking_uri": self.uri, "publish_bucket": "secret-bucket", "reviewed_by": "someone"}
        with st._step_span(params, "tune"):                                  # noqa: SLF001
            pass
        trace = mlflow.get_trace(mlflow.get_last_active_trace_id())
        span = trace.data.spans[0]
        self.assertEqual(span.name, "pipeline-step tune")
        self.assertEqual(span.inputs, {"mode": "tune", "run_id": "run-1", "trials": "6", "search": "optuna",
                                       "include_numpy_models": "only"})
        self.assertEqual(mlflow.get_experiment(trace.info.experiment_id).name, "my-experiment")

    def test_a_failing_step_is_recorded_as_an_error_returns_1_and_writes_its_failure_file(self):
        import mlflow

        root = self.root / "sm"
        (root / "input" / "config").mkdir(parents=True)
        (root / "input" / "config" / "hyperparameters.json").write_text(
            json.dumps({"mode": "prepare", "mlflow_tracking_uri": self.uri}))   # prepare without a bucket: a ValueError
        with mock.patch.dict(os.environ, {"SM_ROOT": str(root)}):
            self.assertEqual(st.main([]), 1)
        self.assertIn("publish_bucket", (root / "output" / "failure").read_text())
        trace = mlflow.get_trace(mlflow.get_last_active_trace_id())
        self.assertEqual(trace.data.spans[0].name, "pipeline-step prepare")
        self.assertEqual(str(trace.data.spans[0].status.status_code), "SpanStatusCode.ERROR")

    def test_a_tracking_address_the_project_refuses_leaves_the_step_running(self):
        root = self.root / "sm2"
        (root / "input" / "config").mkdir(parents=True)
        (root / "input" / "config" / "hyperparameters.json").write_text(
            json.dumps({"mode": "tune", "mlflow_tracking_uri": "http://example.com:5000"}))
        with mock.patch.dict(os.environ, {"SM_ROOT": str(root)}), mock.patch.object(st, "_run_mode", return_value=0) as run:
            self.assertEqual(st.main([]), 0)
        run.assert_called_once()
        self.assertFalse(tracing.enabled())


if __name__ == "__main__":
    unittest.main()
