"""The tuning run written live, and the resource run: against a real local MLflow (SQLite). Skipped without the tracking extra."""

import importlib.util
import os
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")

from sepsis_warning.data import generate_synthetic, load_patients
from sepsis_warning.data.splits import split_patients
from sepsis_warning.training import tuning

HAVE_MLFLOW = importlib.util.find_spec("mlflow") is not None
HAVE_PSUTIL = importlib.util.find_spec("psutil") is not None


@unittest.skipUnless(HAVE_MLFLOW, "needs the tracking extra")
class LiveTuningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.data = cls.root / "data"
        generate_synthetic(cls.data, source_size=160, external_size=30)
        (cls.data / "SYNTHETIC.json").write_text("{}")
        cls.train = split_patients(load_patients(cls.data), 42)["train"]

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def search(self, store, log, **kwargs):
        hooks = {"on_start": log.start, "on_trial": log.trial, "on_model": log.model_done}
        return tuning.run_search(self.train, folds=2, trials=1, seed=5, max_stays=70, progress=lambda _: None,
                                 only=["logistic_regression", "random_forest"], **hooks, **kwargs)

    def client(self, store):
        from mlflow.tracking import MlflowClient

        return MlflowClient(tracking_uri=store, registry_uri=store)

    def test_each_trial_is_in_mlflow_before_the_search_ends_and_matches_the_after_the_fact_log(self):
        from sepsis_warning.lifecycle.tracking import TUNING_ARTIFACTS, TUNING_EXPERIMENT, TuningRunLog, log_tuning

        store = f"sqlite:///{self.root / 'live' / 'mlflow.db'}"
        log = TuningRunLog(store, system_metrics=False)
        seen = []
        original = log.trial

        def watch(row):
            original(row)
            client = self.client(store)
            runs = client.search_runs([client.get_experiment_by_name(TUNING_EXPERIMENT).experiment_id])
            seen.append((len([r for r in runs if r.data.tags.get("run_kind") == "tuning_trial"]),
                         client.get_run(log.run_id).info.status))

        log.trial = watch
        hooks = {"on_start": log.start, "on_trial": log.trial, "on_model": log.model_done}
        results, summary, tuned = tuning.run_search(self.train, folds=2, trials=1, seed=5, max_stays=70,
                                                    progress=lambda _: None, only=["logistic_regression", "random_forest"],
                                                    **hooks)
        # Trials arrive one at a time while the parent run is still RUNNING.
        self.assertEqual([count for count, _ in seen], list(range(1, len(results) + 1)))
        self.assertEqual({status for _, status in seen}, {"RUNNING"})
        output = self.root / "live-output"
        tuning.write_outputs(output, results, summary, tuned, models_config_sha256="a" * 64, space_sha256="b" * 64,
                             data_note="synthetic_fixture")
        parent = log.finish(output)
        client = self.client(store)
        self.assertEqual(client.get_run(parent).info.status, "FINISHED")
        self.assertEqual(client.get_run(parent).data.tags["logged"], "live")
        trials = [r for r in client.search_runs([client.get_experiment_by_name(TUNING_EXPERIMENT).experiment_id])
                  if r.data.tags.get("run_kind") == "tuning_trial"]
        self.assertEqual(len(trials), len(results))
        self.assertEqual(sorted(r.data.tags["mlflow.runName"] for r in trials),
                         sorted(f"{m}-{t}" for m, t in zip(results["model"], results["trial"], strict=True)))
        for model, best in summary["models"].items():       # exactly the winner of each model carries best=true
            winners = [r for r in trials if r.data.tags["model"] == model and r.data.tags["best"] == "true"]
            self.assertEqual([int(r.data.tags["mlflow.runName"].rsplit("-", 1)[1]) for r in winners], [best["trial"]])
        self.assertEqual({a.path for a in client.list_artifacts(parent)}, set(TUNING_ARTIFACTS) | {"tables"})
        parent_run = client.get_run(parent)
        self.assertEqual({item.dataset.name for item in parent_run.inputs.dataset_inputs}, {"train"})
        self.assertEqual(parent_run.data.params["space_sha256"], "b" * 64)
        self.assertIn("best.logistic_regression.cv_ap_mean", parent_run.data.metrics)
        self.assertIn("peak.process_rss_mb", parent_run.data.metrics)
        for run in [parent_run, *trials]:
            self.assertFalse([k for k in run.data.metrics if any(w in k for w in ("validation", "internal_test", "external_test"))])

        # The after-the-fact log writes the same trials and the same per-model figures.
        other = f"sqlite:///{self.root / 'after' / 'mlflow.db'}"
        after = log_tuning(output, other)
        later = self.client(other)
        again = [r for r in later.search_runs([later.get_experiment_by_name(TUNING_EXPERIMENT).experiment_id])
                 if r.data.tags.get("run_kind") == "tuning_trial"]
        self.assertEqual(sorted(r.data.tags["mlflow.runName"] for r in again), sorted(r.data.tags["mlflow.runName"] for r in trials))
        self.assertEqual({k: v for k, v in later.get_run(after).data.metrics.items() if k.startswith(("best.", "reference.", "gain."))},
                         {k: v for k, v in parent_run.data.metrics.items() if k.startswith(("best.", "reference.", "gain."))})

    def test_a_tracking_problem_stops_the_logging_and_never_the_search(self):
        from sepsis_warning.lifecycle.tracking import TuningRunLog

        class Broken:
            def __getattr__(self, name):
                def fail(*args, **kwargs):
                    raise RuntimeError("tracking store is down")
                return fail

        log = TuningRunLog(f"sqlite:///{self.root / 'broken.db'}", mlflow_module=Broken(), system_metrics=False)
        results, _, _ = self.search(None, log)
        self.assertGreater(len(results), 0)
        self.assertTrue(log.broken)
        self.assertIsNone(log.finish(self.root))

    def test_a_search_that_raises_closes_the_run_as_failed(self):
        from sepsis_warning.lifecycle.tracking import TuningRunLog

        store = f"sqlite:///{self.root / 'failed' / 'mlflow.db'}"
        log = TuningRunLog(store, system_metrics=False)

        def explode(row):
            log.trial(row)
            raise ValueError("boom")

        with self.assertRaises(ValueError):
            try:
                tuning.run_search(self.train, folds=2, trials=1, seed=5, max_stays=70, progress=lambda _: None,
                                  only=["logistic_regression"], on_start=log.start, on_trial=explode)
            except ValueError as error:
                log.fail(error)
                raise
        client = self.client(store)
        run = client.get_run(log.run_id)
        self.assertEqual(run.info.status, "FAILED")
        self.assertIn("boom", run.data.tags["error"])


@unittest.skipUnless(HAVE_MLFLOW, "needs the tracking extra")
class ResourceRunTests(unittest.TestCase):
    def test_peak_figures_and_the_cgroup_reader_skip_what_they_cannot_read(self):
        from sepsis_warning.lifecycle import tracking

        figures = tracking.peak_usage()
        self.assertTrue(all(isinstance(v, float) and v >= 0 for v in figures.values()))
        with tempfile.TemporaryDirectory() as temp:
            unlimited, limited = Path(temp) / "max", Path(temp) / "limit"
            unlimited.write_text("max\n")
            limited.write_text(str(16384 * 1048576))
            self.assertIsNone(tracking._cgroup_mb([str(unlimited)]))              # noqa: SLF001
            self.assertEqual(tracking._cgroup_mb([str(Path(temp) / "none"), str(limited)]), 16384.0)   # noqa: SLF001
            self.assertIsNone(tracking._cgroup_mb([str(Path(temp) / "none")]))    # noqa: SLF001

    def test_a_resource_run_has_its_tags_peaks_and_sampled_series(self):
        from mlflow.tracking import MlflowClient

        from sepsis_warning.lifecycle.tracking import RESOURCES_EXPERIMENT, ResourceRun

        store = f"sqlite:///{tempfile.mkdtemp()}/mlflow.db"
        with mock_env(MLFLOW_SYSTEM_METRICS_SAMPLING_INTERVAL="0.1", SEPSIS_PIPELINE_RUN="run-1"):
            with ResourceRun(store, "train") as monitor:
                run_id = monitor.run_id
                sum(i * i for i in range(2_000_000))        # something to measure
                import time

                time.sleep(0.6)
            monitor.stop()                                  # a second stop does nothing
        client = MlflowClient(tracking_uri=store, registry_uri=store)
        run = client.get_run(run_id)
        self.assertEqual(run.info.status, "FINISHED")
        self.assertEqual((run.data.tags["run_kind"], run.data.tags["step"], run.data.tags["pipeline_run"]),
                         ("resources", "train", "run-1"))
        self.assertIn("peak.process_rss_mb", run.data.metrics)
        self.assertIn("no patient rows", client.get_experiment_by_name(RESOURCES_EXPERIMENT).tags["mlflow.note.content"])
        if HAVE_PSUTIL:
            self.assertEqual(run.data.tags["system_metrics"], "true")
            self.assertTrue(client.get_metric_history(run_id, "system/cpu_utilization_percentage"))
            self.assertIn("peak.cpu_percent", run.data.metrics)
            self.assertIn("peak.system_memory_mb", run.data.metrics)

    def test_an_error_in_the_block_closes_the_run_as_failed_and_is_raised(self):
        from mlflow.tracking import MlflowClient

        from sepsis_warning.lifecycle.tracking import ResourceRun

        store = f"sqlite:///{tempfile.mkdtemp()}/mlflow.db"
        monitor = ResourceRun(store, "train", system_metrics=False)
        with self.assertRaises(ZeroDivisionError):
            with monitor:
                run_id = monitor.run_id
                raise ZeroDivisionError("boom")
        self.assertEqual(MlflowClient(tracking_uri=store, registry_uri=store).get_run(run_id).info.status, "FAILED")

    def test_an_unusable_store_is_reported_and_the_block_still_runs(self):
        from sepsis_warning.lifecycle.tracking import ResourceRun

        ran = []
        with ResourceRun("http://example.com:5000", "train") as monitor:       # refused by the tracking-URI rule
            ran.append(monitor.run_id)
        self.assertEqual(ran, [None])


@unittest.skipUnless(HAVE_MLFLOW, "needs the tracking extra")
class TrainingResourceRunTests(unittest.TestCase):
    def test_train_closes_its_resource_run_before_the_selection_run_and_can_skip_it(self):
        from mlflow.tracking import MlflowClient

        from sepsis_warning.cli import run_experiment
        from sepsis_warning.lifecycle.tracking import RESOURCES_EXPERIMENT, SELECTION_EXPERIMENT

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "data"
            generate_synthetic(data, source_size=120, external_size=20)
            (data / "SYNTHETIC.json").write_text("{}")
            store = f"sqlite:///{root / 'store' / 'mlflow.db'}"
            base = {"data": data, "splits": None, "seed": 42, "window": 6, "budget": 0.2, "cooldown": 6,
                    "splits_summary": None, "dvc_lock": None, "mlflow_uri": store, "register_model": False}
            run_experiment(Namespace(output=root / "with", **base))
            run_experiment(Namespace(output=root / "without", system_metrics=False, **base))
            client = MlflowClient(tracking_uri=store, registry_uri=store)
            resources = client.search_runs([client.get_experiment_by_name(RESOURCES_EXPERIMENT).experiment_id])
            selection = client.search_runs([client.get_experiment_by_name(SELECTION_EXPERIMENT).experiment_id],
                                           filter_string="tags.run_kind = 'selection'")
            self.assertEqual(len(selection), 2)                       # both trained and were logged: no active-run clash
            self.assertEqual([r.data.tags["step"] for r in resources], ["train"])     # only the first asked for it
            self.assertEqual(resources[0].info.status, "FINISHED")


class mock_env:  # noqa: N801 - a context manager used like a function
    def __init__(self, **values):
        self.values, self.old = values, {}

    def __enter__(self):
        for key, value in self.values.items():
            self.old[key] = os.environ.get(key)
            os.environ[key] = value

    def __exit__(self, *_):
        for key, value in self.old.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


if __name__ == "__main__":
    unittest.main()
