"""Aggregate CSV tables are also logged as MLflow tables, with the allow-list that keeps stay-level files out."""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")

import pandas as pd

HAVE_MLFLOW = importlib.util.find_spec("mlflow") is not None


@unittest.skipUnless(HAVE_MLFLOW, "needs the tracking extra")
class TableTests(unittest.TestCase):
    def setUp(self):
        import mlflow

        self.mlflow = mlflow
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.store = f"sqlite:///{self.root / 'store' / 'mlflow.db'}"
        (self.root / "store").mkdir()
        mlflow.set_tracking_uri(self.store)
        mlflow.set_registry_uri(self.store)

    def tearDown(self):
        self.mlflow.end_run()
        self.temp.cleanup()

    def test_a_report_table_is_logged_as_a_table_beside_its_file_and_reads_back(self):
        from sepsis_warning.lifecycle.tracking import log_report_artifacts

        report = self.root / "report"
        report.mkdir()
        table = pd.DataFrame({"Model": ["random_forest", "sirs_rule"], "Utility": [0.379, 0.018], "Note": ["selected", None]})
        table.to_csv(report / "metrics_table.csv", index=False)
        (report / "metrics_table.md").write_text("| Model |\n")
        experiment = self.mlflow.create_experiment("t", artifact_location=(self.root / "store").as_uri())
        self.mlflow.set_experiment(experiment_id=experiment)       # load_table reads the current experiment
        with self.mlflow.start_run() as run:
            pass
        names = log_report_artifacts(report, self.store, run.info.run_id, ("metrics_table.csv", "metrics_table.md"))
        self.assertEqual(names, ["metrics_table.csv", "metrics_table.md"])
        paths = {a.path for a in self.mlflow.tracking.MlflowClient().list_artifacts(run.info.run_id, "model-report")}
        self.assertEqual(paths, {"model-report/metrics_table.csv", "model-report/metrics_table.md", "model-report/tables"})
        loaded = self.mlflow.load_table("model-report/tables/metrics_table.json", run_ids=[run.info.run_id])
        self.assertEqual(list(loaded["Model"]), ["random_forest", "sirs_rule"])
        self.assertAlmostEqual(float(loaded["Utility"][0]), 0.379)

    def test_only_allow_listed_aggregate_tables_are_accepted(self):
        from sepsis_warning.lifecycle.tracking import NEVER_LOGGED, TABLE_FILES, log_csv_table

        self.assertFalse(TABLE_FILES & NEVER_LOGGED)
        for name in ("validation_scores.csv", "held_out_predictions.csv", "split_manifest.csv", "anything_else.csv"):
            (self.root / name).write_text("a\n1\n")
            with self.assertRaises(ValueError):
                log_csv_table(self.mlflow, self.root / name, "tables")

    def test_big_empty_and_failing_tables_are_skipped_without_raising(self):
        from sepsis_warning.lifecycle import tracking

        path = self.root / "metrics_table.csv"
        pd.DataFrame({"a": range(tracking.MAX_TABLE_ROWS + 1)}).to_csv(path, index=False)
        self.assertFalse(tracking.log_csv_table(self.mlflow, path, "tables"))
        pd.DataFrame({"a": []}).to_csv(path, index=False)
        self.assertFalse(tracking.log_csv_table(self.mlflow, path, "tables"))
        pd.DataFrame({"a": [1]}).to_csv(path, index=False)

        class Broken:
            def log_table(self, **_):
                raise RuntimeError("store down")

        self.assertFalse(tracking.log_csv_table(Broken(), path, "tables"))

    def test_the_tuning_trials_and_the_candidate_comparison_are_tables_too(self):
        from sepsis_warning.cli import run_experiment
        from sepsis_warning.data import generate_synthetic, load_patients
        from sepsis_warning.data.splits import split_patients
        from sepsis_warning.lifecycle.tracking import log_run, log_tuning
        from sepsis_warning.training import tuning

        data = self.root / "data"
        generate_synthetic(data, source_size=120, external_size=20)
        (data / "SYNTHETIC.json").write_text("{}")
        results, summary, tuned = tuning.run_search(split_patients(load_patients(data), 42)["train"], folds=2, trials=1, seed=5,
                                                    max_stays=60, only=["logistic_regression"], progress=lambda _: None)
        out = self.root / "tune"
        tuning.write_outputs(out, results, summary, tuned, models_config_sha256="a" * 64, space_sha256="b" * 64, data_note="synthetic_fixture")
        parent = log_tuning(out, self.store)
        loaded = self.mlflow.load_table("tables/tuning_results.json", run_ids=[parent])
        self.assertEqual(len(loaded), len(results))
        self.assertEqual(set(loaded["model"]), {"logistic_regression"})

        from argparse import Namespace

        run_dir = self.root / "run"
        run_experiment(Namespace(data=data, splits=None, output=run_dir, seed=42, window=6, budget=0.2, cooldown=6,
                                 splits_summary=None, dvc_lock=None, mlflow_uri=None, register_model=False))
        selection = log_run(run_dir, self.store)
        candidates = self.mlflow.load_table("tables/validation_models.json", run_ids=[selection])
        self.assertIn("random_forest", set(candidates["model"]))
        self.assertNotIn("validation_scores.csv", {a.path for a in self.mlflow.tracking.MlflowClient().list_artifacts(selection)})


if __name__ == "__main__":
    unittest.main()
