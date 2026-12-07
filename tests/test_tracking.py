"""L01 run metadata and MLflow logging, without needing MLflow installed."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from sepsis_warning.lifecycle.tracking import (
    EVALUATION_EXPERIMENT_NAME,
    EVALUATION_REPORT_FILES,
    EXPERIMENT_DESCRIPTIONS,
    LOGGABLE_ARTIFACTS,
    MONITORING_EXPERIMENT,
    NEVER_LOGGED,
    RESOURCES_EXPERIMENT,
    SELECTION_EXPERIMENT,
    SELECTION_REPORT_FILES,
    TUNING_EXPERIMENT,
    check_tracking_uri,
    dvc_evidence,
    log_monitoring_summary,
    log_report_artifacts,
    log_run,
    log_tuning,
    read_run_pointer,
    run_metadata,
    split_evidence,
)

HAVE_MLFLOW = importlib.util.find_spec("mlflow") is not None

try:
    import yaml
except ImportError:
    yaml = None


def write_summary(directory: Path, seed=42) -> Path:
    path = directory / "splits.csv.summary.json"
    path.write_text(json.dumps({
        "seed": seed,
        "unit": "ICU stay (.psv record); not guaranteed person-disjoint",
        "source_parquet_sha256": "a" * 64,
        "splits_csv_sha256": "b" * 64,
        "counts": {"train": {"stays": 11183, "septic": 1}},
    }))
    return path


class FakeMlflow:
    """Records calls instead of talking to a tracking server."""

    def __init__(self):
        self.calls = []
        self.artifacts = []

    def set_tracking_uri(self, uri):
        self.calls.append(("uri", uri))

    def set_experiment(self, name):
        self.calls.append(("experiment", name))

    def start_run(self, **kwargs):
        fake = self
        self.calls.append(("run", kwargs))

        class Run:
            info = SimpleNamespace(run_id="run-1")

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                fake.calls.append(("end", None))
                return False

        return Run()

    def set_tags(self, tags):
        self.calls.append(("tags", tags))

    def log_params(self, params):
        self.calls.append(("params", params))

    def log_metrics(self, metrics):
        self.calls.append(("metrics", metrics))

    def log_metric(self, name, value, step=None):
        self.calls.append(("metric", (name, value, step)))

    def log_artifact(self, path, artifact_path=None):
        self.artifacts.append(Path(path).name)
        self.artifact_paths = getattr(self, "artifact_paths", []) + [artifact_path]


class Tracking(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def metadata(self, **kwargs):
        return run_metadata(
            42, synthetic=True, window=6, budget=0.2, cooldown=6,
            feature_columns=["HR__last", "HR__mean_6h"], **kwargs,
        )

    def test_split_seed_and_hashes_are_recorded(self):
        metadata = self.metadata(splits_summary=write_summary(self.root))
        self.assertEqual(metadata["seed"], 42)
        self.assertEqual(metadata["split_seed"], 42)
        self.assertEqual(metadata["splits_csv_sha256"], "b" * 64)
        self.assertEqual(metadata["source_parquet_sha256"], "a" * 64)
        self.assertEqual(len(metadata["splits_summary_sha256"]), 64)
        self.assertIn("scikit-learn", metadata["packages"])
        json.dumps(metadata, allow_nan=False)

    def test_seed_mismatch_with_split_is_refused(self):
        with self.assertRaisesRegex(ValueError, "does not match split seed"):
            split_evidence(write_summary(self.root, seed=7), 42)

    def test_incomplete_split_summary_is_refused(self):
        path = self.root / "splits.csv.summary.json"
        path.write_text(json.dumps({"seed": 42}))
        with self.assertRaisesRegex(ValueError, "splits_csv_sha256"):
            split_evidence(path, 42)

    def test_feature_contract_hash_changes_with_columns(self):
        first = self.metadata()["feature_columns_sha256"]
        other = run_metadata(
            42, synthetic=True, window=6, budget=0.2, cooldown=6, feature_columns=["HR__mean_6h", "HR__last"],
        )["feature_columns_sha256"]
        self.assertNotEqual(first, other)

    @unittest.skipIf(yaml is None, "PyYAML not installed")
    def test_dvc_lock_output_hashes_are_recorded(self):
        lock = self.root / "dvc.lock"
        lock.write_text(
            "schema: '2.0'\n"
            "stages:\n"
            "  prepare:\n"
            "    cmd: python -m sepsis_warning prepare\n"
            "    outs:\n"
            "    - path: data/physionet/combined.parquet\n"
            "      md5: 0123456789abcdef0123456789abcdef\n"
        )
        evidence = dvc_evidence(lock)
        self.assertEqual(
            evidence["dvc_outputs"], {"prepare": {"data/physionet/combined.parquet": "0123456789abcdef0123456789abcdef"}},
        )
        self.assertEqual(len(evidence["dvc_lock_sha256"]), 64)

    def test_only_local_tracking_stores_are_allowed(self):
        for uri in ["file:artifacts/mlruns", "sqlite:///artifacts/mlflow.db", "http://127.0.0.1:5000", "artifacts/mlruns"]:
            self.assertEqual(check_tracking_uri(uri), uri)
        for uri in ["https://mlflow.example.com", "databricks", "databricks-uc", "s3://bucket/mlruns"]:
            with self.assertRaisesRegex(ValueError, "approval"):
                check_tracking_uri(uri)

    def test_log_run_sends_aggregates_and_never_patient_level_files(self):
        run_dir = self.root / "run"
        run_dir.mkdir()
        (run_dir / "run_metadata.json").write_text(json.dumps(self.metadata(splits_summary=write_summary(self.root))))
        (run_dir / "metrics.json").write_text(json.dumps({
            "selected_model": "logistic_regression", "threshold": 0.4,
            "validation_models": [
                {"model": "constant_prior", "auroc": 0.5, "threshold": 1.01, "median_inferred_lead_hours": None},
                {"model": "logistic_regression", "auroc": 0.74, "average_precision": 0.1, "threshold": 0.4},
            ],
            "held_out": {"internal_test": {"auroc": 0.7, "patients": 10, "median_inferred_lead_hours": None}},
        }))
        (run_dir / "candidate_details.json").write_text(json.dumps({
            "logistic_regression": {"implementation": "numpy", "params": {"C": 0.3}, "fit_seconds": 1.5,
                                    "loss_history": [3.0, 2.0, 1.5]},
        }))
        (run_dir / "config.json").write_text("{}")
        for private in ["held_out_predictions.csv", "split_manifest.csv", "replay.html", "model.joblib"]:
            (run_dir / private).write_text("private")
        fake = FakeMlflow()
        self.assertEqual(log_run(run_dir, "file:" + str(self.root / "mlruns"), mlflow_module=fake), "run-1")
        self.assertEqual(set(fake.artifacts),
                         {"config.json", "selection_metrics.json", "run_metadata.json", "candidate_details.json"})
        self.assertTrue(set(fake.artifacts) <= LOGGABLE_ARTIFACTS)
        selection = json.loads((run_dir / "selection_metrics.json").read_text())
        self.assertNotIn("held_out", selection)
        params = [value for kind, value in fake.calls if kind == "params"]
        metrics = [value for kind, value in fake.calls if kind == "metrics"]
        tags = [value for kind, value in fake.calls if kind == "tags"]
        self.assertEqual(params[0]["seed"], "42")
        self.assertEqual(params[0]["splits_csv_sha256"], "b" * 64)
        self.assertEqual(metrics[0]["validation.auroc"], 0.74)
        self.assertEqual(tags[0]["research_only"], "true")
        # One nested run per candidate, and no held-out test metric anywhere.
        nested = [value for kind, value in fake.calls if kind == "run" and value.get("nested")]
        self.assertEqual([run["run_name"] for run in nested], ["constant_prior", "logistic_regression"])
        for values in metrics:
            self.assertFalse(any("internal_test" in key or "external_test" in key for key in values))
        self.assertNotIn("validation.median_inferred_lead_hours", metrics[1])
        self.assertEqual(metrics[2]["fit_seconds"], 1.5)
        self.assertEqual(params[2]["model.C"], "0.3")
        curve = [value for kind, value in fake.calls if kind == "metric"]
        self.assertEqual(curve, [("training_loss", 3.0, 0), ("training_loss", 2.0, 1), ("training_loss", 1.5, 2)])

    def test_log_run_refuses_a_remote_store_before_reading_anything(self):
        fake = FakeMlflow()
        with self.assertRaises(ValueError):
            log_run(self.root / "missing", "https://mlflow.example.com", mlflow_module=fake)
        self.assertEqual(fake.calls, [])


def write_run_dir(root: Path, metadata: dict, *, sweep: bool = True) -> Path:
    """A finished train folder with the aggregate files, the new threshold sweep and every private file."""
    run_dir = root / "run"
    run_dir.mkdir()
    (run_dir / "run_metadata.json").write_text(json.dumps(metadata))
    (run_dir / "metrics.json").write_text(json.dumps({
        "data_mode": "synthetic_fixture", "selected_model": "logistic_regression", "threshold": 0.4,
        "validation_models": [{"model": "logistic_regression", "auroc": 0.74, "average_precision": 0.1, "threshold": 0.4,
                               "patients": 24, "hours": 1388}]}))
    (run_dir / "config.json").write_text("{}")
    (run_dir / "feature_importance.csv").write_text("level,group,columns,ap_drop_mean\nvariable,MAP,8,0.017\n")
    if sweep:
        (run_dir / "validation_threshold_sweep.csv").write_text(
            "normalized_hourly_utility,early_detection_recall,false_alert_events_per_nonseptic_patient_day,alert_events,"
            "false_alert_events_nonseptic,threshold\n"
            "0.30,0.9,0.50,40,12,0.0\n0.20,0.6,0.10,20,3,0.5\n0.0,0.0,0.0,0,0,1.01\n")
    for private in NEVER_LOGGED:
        (run_dir / private).write_text("private")
    return run_dir


class LineageTests(unittest.TestCase):
    """What reaches MLflow besides the headline metrics: sweep curves, importance, datasets, report files, descriptions."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.metadata = run_metadata(42, synthetic=True, window=6, budget=0.2, cooldown=6, feature_columns=["HR__last"],
                                     splits_summary=write_summary(self.root))
        self.metadata["split_sizes"] = {"train": {"stays": 100, "hours": 5000}, "calibration": {"stays": 20, "hours": 900},
                                        "validation": {"stays": 24, "hours": 1388}}

    def test_no_allow_list_names_a_stay_level_file(self):
        for names in (LOGGABLE_ARTIFACTS, SELECTION_REPORT_FILES, EVALUATION_REPORT_FILES):
            self.assertFalse(set(names) & NEVER_LOGGED, sorted(set(names) & NEVER_LOGGED))
        self.assertTrue({"feature_importance.csv", "validation_threshold_sweep.csv"} <= LOGGABLE_ARTIFACTS)
        for name in ("held_out_predictions.csv", "validation_scores.csv", "validation_predictions.csv",
                     "split_manifest.csv", "replay.html", "fig_failure_examples.png"):
            self.assertIn(name, NEVER_LOGGED)

    def test_log_run_logs_the_importance_and_the_sweep_as_a_curve_and_none_of_the_private_files(self):
        run_dir = write_run_dir(self.root, self.metadata)
        fake = FakeMlflow()
        self.assertEqual(log_run(run_dir, "file:" + str(self.root / "mlruns"), mlflow_module=fake), "run-1")
        self.assertIn("feature_importance.csv", fake.artifacts)
        self.assertIn("validation_threshold_sweep.csv", fake.artifacts)
        self.assertFalse(set(fake.artifacts) & NEVER_LOGGED)
        curve = [value for kind, value in fake.calls if kind == "metric" and value[0].startswith("validation_sweep.")]
        utility = [(step, value) for name, value, step in curve if name == "validation_sweep.utility"]
        self.assertEqual(utility, [(0, 0.30), (500, 0.20), (1010, 0.0)])   # step = threshold x 1000
        self.assertEqual({name for name, _, _ in curve}, {
            "validation_sweep.utility", "validation_sweep.early_detection_recall",
            "validation_sweep.false_alert_events_per_nonseptic_patient_day"})
        self.assertEqual(read_run_pointer(run_dir, "selection"), "run-1")
        with self.assertRaisesRegex(ValueError, "not a evaluation run"):
            read_run_pointer(run_dir, "evaluation")

    def test_a_run_folder_without_a_sweep_still_logs(self):
        run_dir = write_run_dir(self.root, self.metadata, sweep=False)
        fake = FakeMlflow()
        log_run(run_dir, "file:" + str(self.root / "mlruns"), mlflow_module=fake)
        self.assertFalse([1 for kind, value in fake.calls if kind == "metric"])

    def test_report_files_are_attached_from_the_allow_list_only(self):
        report = self.root / "report"
        report.mkdir()
        for name in (*SELECTION_REPORT_FILES, "fig_failure_examples.png", "held_out_predictions.csv", "replay.html"):
            (report / name).write_text("x")
        fake = FakeMlflow()
        attached = log_report_artifacts(report, "sqlite:///x.db", "run-9", SELECTION_REPORT_FILES, mlflow_module=fake)
        self.assertEqual(set(attached), set(SELECTION_REPORT_FILES))
        self.assertEqual(set(fake.artifacts), set(SELECTION_REPORT_FILES))
        self.assertEqual(set(fake.artifact_paths), {"model-report"})
        self.assertIn(("run", {"run_id": "run-9"}), fake.calls)
        for refused in ("fig_failure_examples.png", "held_out_predictions.csv", "replay.html", "split_manifest.csv"):
            with self.assertRaisesRegex(ValueError, "not an aggregate report file"):
                log_report_artifacts(report, "sqlite:///x.db", "run-9", (refused,), mlflow_module=fake)

    def test_the_evaluation_experiment_name_matches_the_one_frozen_evaluation_uses(self):
        from sepsis_warning.evaluation.frozen import EVALUATION_EXPERIMENT

        self.assertEqual(EVALUATION_EXPERIMENT, EVALUATION_EXPERIMENT_NAME)
        self.assertEqual(set(EXPERIMENT_DESCRIPTIONS), {TUNING_EXPERIMENT, SELECTION_EXPERIMENT, EVALUATION_EXPERIMENT_NAME,
                                                        MONITORING_EXPERIMENT, RESOURCES_EXPERIMENT})


@unittest.skipUnless(HAVE_MLFLOW, "needs the tracking extra")
class LineageInMlflowTests(unittest.TestCase):
    """The same logging against a real SQLite store: datasets, curves and descriptions as the MLflow UI shows them."""

    def setUp(self):
        from mlflow.tracking import MlflowClient

        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)
        self.uri = f"sqlite:///{self.root / 'store' / 'mlflow.db'}"
        self.client = MlflowClient(tracking_uri=self.uri, registry_uri=self.uri)
        self.metadata = run_metadata(42, synthetic=True, window=6, budget=0.2, cooldown=6, feature_columns=["HR__last"],
                                     splits_summary=write_summary(self.root))
        self.metadata["split_sizes"] = {"train": {"stays": 100, "hours": 5000}, "calibration": {"stays": 20, "hours": 900},
                                        "validation": {"stays": 24, "hours": 1388}}

    def experiment_runs(self, name):
        return self.client.search_runs([self.client.get_experiment_by_name(name).experiment_id])

    def test_a_selection_run_records_its_splits_curves_importance_and_a_description(self):
        run_id = log_run(write_run_dir(self.root, self.metadata), self.uri)
        run = self.client.get_run(run_id)
        inputs = {item.dataset.name: item for item in run.inputs.dataset_inputs}
        self.assertEqual(set(inputs), {"train", "calibration", "validation"})
        tags = {tag.key: tag.value for tag in inputs["validation"].tags}
        self.assertEqual((tags["stays"], tags["hours"], tags["data_mode"]), ("24", "1388", "synthetic_fixture"))
        self.assertEqual(tags["source_parquet_sha256"], "a" * 64)
        self.assertEqual(tags["splits_csv_sha256"], "b" * 64)
        self.assertEqual(tags["mlflow.data.context"], "validation")
        self.assertEqual(json.loads(inputs["validation"].dataset.profile)["num_rows"], 1)   # one summary row, not patient rows
        history = self.client.get_metric_history(run_id, "validation_sweep.utility")
        self.assertEqual([(m.step, m.value) for m in history], [(0, 0.30), (500, 0.20), (1010, 0.0)])
        names = {item.path for item in self.client.list_artifacts(run_id)}
        self.assertIn("feature_importance.csv", names)
        self.assertFalse(names & NEVER_LOGGED)
        description = self.client.get_experiment_by_name(SELECTION_EXPERIMENT).tags["mlflow.note.content"]
        self.assertIn("VALIDATION", description)

    def test_a_description_that_a_person_wrote_is_not_replaced(self):
        log_run(write_run_dir(self.root, self.metadata), self.uri)
        experiment = self.client.get_experiment_by_name(SELECTION_EXPERIMENT)
        self.client.set_experiment_tag(experiment.experiment_id, "mlflow.note.content", "written by the team")
        second = self.root / "again"
        second.mkdir()
        log_run(write_run_dir(second, self.metadata), self.uri)
        self.assertEqual(self.client.get_experiment_by_name(SELECTION_EXPERIMENT).tags["mlflow.note.content"],
                         "written by the team")

    def test_report_files_land_in_the_selection_run_under_model_report(self):
        run_id = log_run(write_run_dir(self.root, self.metadata), self.uri)
        report = self.root / "report"
        report.mkdir()
        for name in ("metrics_table.md", "metrics_table.csv", "fig_pr_curves.png", "fig_failure_examples.png"):
            (report / name).write_text("x")
        attached = log_report_artifacts(report, self.uri, run_id, SELECTION_REPORT_FILES)
        self.assertEqual(set(attached), {"metrics_table.md", "metrics_table.csv", "fig_pr_curves.png"})
        self.assertEqual({item.path for item in self.client.list_artifacts(run_id, "model-report")},
                         {f"model-report/{name}" for name in attached})
        self.assertFalse({item.path for item in self.client.list_artifacts(run_id)} & NEVER_LOGGED)

    def test_a_tuning_run_records_the_train_split_only(self):
        tuning = self.root / "tune"
        tuning.mkdir()
        (tuning / "tuning_best.json").write_text(json.dumps({
            "selection_metric": "ap", "folds": 3, "trials_per_model": 2, "seed": 42, "stays_used": 80, "hours_used": 4000,
            "window_hours": 6, "data": "synthetic_fixture", "source_parquet_sha256": "a" * 64,
            "splits_csv_sha256": "b" * 64,
            "models": {"m": {"cv_ap_mean": 0.2, "reference_cv_ap_mean": 0.1, "ap_gain_over_reference": 0.1, "trial": 1}}}))
        (tuning / "tuning_results.csv").write_text(
            "model,trial,is_reference,params,cv_ap_mean,cv_ap_std,cv_auroc_mean,cv_auroc_std,folds_scored,fit_seconds\n"
            'm,0,True,"{}",0.1,0.01,0.6,0.01,3,1.0\nm,1,False,"{}",0.2,0.01,0.7,0.01,3,1.0\n')
        run_id = log_tuning(tuning, self.uri)
        inputs = self.client.get_run(run_id).inputs.dataset_inputs
        self.assertEqual([(item.dataset.name, {t.key: t.value for t in item.tags}["mlflow.data.context"])
                          for item in inputs], [("train", "tuning")])
        self.assertIn("cross-validation on the TRAINING split only".lower(),
                      self.client.get_experiment_by_name(TUNING_EXPERIMENT).tags["mlflow.note.content"].lower())

    def test_the_monitoring_summary_is_aggregate_numbers_in_its_own_experiment(self):
        summary = {"rows": {"current": 320, "reference": 5000}, "drifted_share": 0.04, "drifted_columns": 3.0,
                   "score_drift": {"value": 0.12, "drifted": False}, "alert_rate": {"ratio": 1.4}, "bundle": "e9a379215aa5"}
        run_id = log_monitoring_summary(summary, self.uri, bundle_sha256="e9a379215aa5" + "0" * 52)
        run = self.client.get_run(run_id)
        self.assertEqual({k: run.data.metrics[k] for k in ("rows_current", "drifted_share", "score_drift_value",
                                                            "alert_rate_ratio")},
                         {"rows_current": 320.0, "drifted_share": 0.04, "score_drift_value": 0.12, "alert_rate_ratio": 1.4})
        self.assertEqual(run.data.tags["bundle_sha256"], "e9a379215aa5" + "0" * 52)
        self.assertEqual(self.experiment_runs(MONITORING_EXPERIMENT)[0].info.run_id, run_id)


if __name__ == "__main__":
    unittest.main()
