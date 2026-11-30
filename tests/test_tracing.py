"""MLflow tracing is off unless MLFLOW_TRACKING_URI is set, never breaks a call, and records spans when it is on."""

import importlib.util
import os
import tempfile
import unittest
from unittest import mock

from sepsis_warning.lifecycle import tracing

HAVE_MLFLOW = importlib.util.find_spec("mlflow") is not None


class OffByDefaultTests(unittest.TestCase):
    def setUp(self):
        tracing._ENABLED = False  # pylint: disable=protected-access

    def test_without_a_tracking_uri_nothing_is_enabled(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("MLFLOW_TRACKING_URI", None)
            self.assertFalse(tracing.setup_tracing())
        self.assertFalse(tracing.enabled())

    def test_a_decorated_function_and_a_command_span_do_nothing_while_off(self):
        @tracing.traced("add")
        def add(a, b):
            return a + b
        self.assertEqual(add(2, 3), 5)
        with tracing.command_span("noop", {"a": 1}):
            pass

    def test_a_server_the_project_rules_do_not_allow_leaves_tracing_off(self):
        with mock.patch.dict(os.environ, {"MLFLOW_TRACKING_URI": "http://52.95.110.1:5000"}):
            os.environ.pop("SEPSIS_MLFLOW_HOSTS", None)
            self.assertFalse(tracing.setup_tracing())
        self.assertFalse(tracing.enabled())

    @unittest.skipUnless(HAVE_MLFLOW, "needs the tracking extra")
    def test_a_team_server_named_in_sepsis_mlflow_hosts_is_accepted(self):
        env = {"MLFLOW_TRACKING_URI": "http://52.95.110.1:5000", "SEPSIS_MLFLOW_HOSTS": "52.95.110.1"}
        with mock.patch.dict(os.environ, env):
            with mock.patch("mlflow.set_tracking_uri"), mock.patch("mlflow.set_experiment") as experiment:
                self.assertTrue(tracing.setup_tracing())
        experiment.assert_called_once_with("my-experiment")

    def test_a_broken_tracking_setup_is_reported_not_raised(self):
        with mock.patch.dict(os.environ, {"MLFLOW_TRACKING_URI": "sqlite:///"}):
            with mock.patch.dict("sys.modules", {"mlflow": None}):   # mlflow cannot be imported
                self.assertFalse(tracing.setup_tracing())
        self.assertFalse(tracing.enabled())


@unittest.skipUnless(HAVE_MLFLOW, "needs the tracking extra")
class RecordsSpansTests(unittest.TestCase):
    def tearDown(self):
        tracing._ENABLED = False  # pylint: disable=protected-access

    def test_the_default_experiment_is_my_experiment_and_a_call_becomes_a_trace(self):
        import mlflow
        with tempfile.TemporaryDirectory() as tmp:
            env = {"MLFLOW_TRACKING_URI": f"sqlite:///{tmp}/mlflow.db", "MLFLOW_DISABLE_AGENT_HINT": "1"}
            with mock.patch.dict(os.environ, env):
                os.environ.pop("MLFLOW_EXPERIMENT_NAME", None)
                self.assertTrue(tracing.setup_tracing())

                @tracing.traced("double")
                def double(value):
                    return value * 2
                self.assertEqual(double(21), 42)
                trace_id = mlflow.get_last_active_trace_id()
                mlflow.flush_trace_async_logging()
                trace = mlflow.get_trace(trace_id)
                self.assertEqual(mlflow.get_experiment(trace.info.experiment_id).name, "my-experiment")
                span = trace.data.spans[0]
                self.assertEqual((span.name, span.inputs, span.outputs), ("double", {"value": 21}, 42))


if __name__ == "__main__":
    unittest.main()
