"""``tune --search optuna``: TPE sampling and median pruning on the same folds and score as the random search."""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_DISABLE_TELEMETRY", "true")

import math

from sepsis_warning.data import generate_synthetic, load_patients
from sepsis_warning.data.splits import split_patients
from sepsis_warning.training import tuning

HAVE_OPTUNA = importlib.util.find_spec("optuna") is not None
HAVE_MLFLOW = importlib.util.find_spec("mlflow") is not None


def stats(ap, folds=3):
    return {"cv_ap_mean": ap, "cv_ap_std": 0.01, "cv_auroc_mean": 0.9, "cv_auroc_std": 0.01, "folds_scored": folds, "fit_seconds": 0.0}


@unittest.skipUnless(HAVE_OPTUNA, "needs the tuning extra (optuna)")
class OptunaSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        data = cls.root / "data"
        generate_synthetic(data, source_size=160, external_size=30)
        (data / "SYNTHETIC.json").write_text("{}")
        cls.train = split_patients(load_patients(data), 42)["train"]

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def search(self, **kwargs):
        options = {"folds": 3, "trials": 4, "seed": 7, "max_stays": 70, "only": ["logistic_regression"], "search": "optuna",
                   "progress": lambda _: None}
        return tuning.run_search(self.train, **{**options, **kwargs})

    def test_it_returns_the_same_shapes_as_the_random_search_with_the_reference_first(self):
        results, summary, tuned = self.search()
        self.assertEqual(list(results.columns), tuning.RESULT_COLUMNS)
        rows = results.to_dict("records")
        self.assertEqual([r["trial"] for r in rows], list(range(len(rows))))
        self.assertTrue(rows[0]["is_reference"] and not rows[0]["pruned"])
        self.assertLessEqual(len(rows), 4 + 1)                            # the reference and at most `trials` more
        self.assertEqual(len({r["params"] for r in rows}), len(rows))     # a configuration is never fitted twice
        self.assertEqual(summary["search"], "optuna")
        best = summary["models"]["logistic_regression"]
        self.assertEqual(tuned["logistic_regression"]["params"], best["params"])
        self.assertFalse(rows[best["trial"]]["pruned"])
        self.assertEqual(best["configurations_tried"], len(rows))

    def test_the_same_seed_proposes_the_same_configurations(self):
        first, _, _ = self.search()
        again, _, _ = self.search()
        self.assertEqual(list(first["params"]), list(again["params"]))
        self.assertEqual(list(first["cv_ap_mean"]), list(again["cv_ap_mean"]))

    def test_the_hooks_see_every_trial_in_order_and_each_model_once(self):
        seen, done = [], []
        results, _, _ = self.search(on_trial=seen.append, on_model=lambda name, best: done.append(name))
        self.assertEqual([r["trial"] for r in seen], list(results["trial"]))
        self.assertEqual(done, ["logistic_regression"])

    def test_poor_trials_are_pruned_after_a_fold_and_never_win(self):
        import optuna

        calls = []

        def fake(kind, params, table, columns, folds, seed, after_fold=None):
            calls.append(params["C"])
            ap = 0.2 if params["C"] < 0.1 else 0.8                  # C 0.01 and 0.03 are poor from the first fold
            for step in (1, 2, 3):
                if after_fold is not None:
                    after_fold(step, ap)
            return stats(ap)

        # A fixed threshold stands in for the median so the test does not depend on what the sampler proposes first.
        with mock.patch.object(tuning, "cross_validate", fake), \
             mock.patch("optuna.pruners.MedianPruner", lambda **_: optuna.pruners.ThresholdPruner(lower=0.5)):
            results, summary, _ = self.search(trials=5)
        rows = results.to_dict("records")
        pruned = [r for r in rows if r["pruned"]]
        self.assertEqual(sorted(json.loads(r["params"])["C"] for r in pruned), [0.01, 0.03])
        for row in pruned:
            self.assertEqual(row["folds_scored"], 1)                   # stopped after the first fold
            self.assertTrue(math.isnan(row["cv_auroc_mean"]))
        self.assertEqual(len(calls), len(rows))                        # one cross-validation per recorded configuration
        best = summary["models"]["logistic_regression"]
        self.assertEqual(best["configurations_pruned"], 2)
        self.assertFalse(rows[best["trial"]]["pruned"])
        self.assertGreaterEqual(best["cv_ap_mean"], 0.8)

    def test_a_bad_search_name_is_refused(self):
        with self.assertRaisesRegex(ValueError, "search must be"):
            self.search(search="grid")

    def test_the_random_search_is_unchanged_and_marks_nothing_pruned(self):
        results, summary, _ = self.search(search="random", trials=2)
        self.assertFalse(results["pruned"].any())
        self.assertEqual(summary["search"], "random")


@unittest.skipUnless(HAVE_OPTUNA and HAVE_MLFLOW, "needs optuna and the tracking extra")
class OptunaInMlflowTests(unittest.TestCase):
    def test_pruned_trials_are_tagged_and_the_parent_records_the_search(self):
        from mlflow.tracking import MlflowClient

        from sepsis_warning.lifecycle.tracking import TUNING_EXPERIMENT, TuningRunLog

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "data"
            generate_synthetic(data, source_size=160, external_size=30)
            (data / "SYNTHETIC.json").write_text("{}")
            train = split_patients(load_patients(data), 42)["train"]
            store = f"sqlite:///{root / 'store' / 'mlflow.db'}"
            log = TuningRunLog(store, system_metrics=False)

            def fake(kind, params, table, columns, folds, seed, after_fold=None):
                ap = 0.2 if params["C"] < 0.1 else 0.8
                for step in (1, 2, 3):
                    if after_fold is not None:
                        after_fold(step, ap)
                return stats(ap)

            import optuna

            with mock.patch.object(tuning, "cross_validate", fake), \
                 mock.patch("optuna.pruners.MedianPruner", lambda **_: optuna.pruners.ThresholdPruner(lower=0.5)):
                results, _, _ = tuning.run_search(train, folds=3, trials=5, seed=7, max_stays=70, only=["logistic_regression"],
                                                  search="optuna", on_start=log.start, on_trial=log.trial,
                                                  on_model=log.model_done, progress=lambda _: None)
            output = root / "out"
            output.mkdir()
            (output / "tuning_best.json").write_text(json.dumps({"selection_metric": "cv_ap_mean", "stays_used": 70, "hours_used": 1}))
            results.to_csv(output / "tuning_results.csv", index=False)
            parent = log.finish(output)
            client = MlflowClient(tracking_uri=store, registry_uri=store)
            runs = client.search_runs([client.get_experiment_by_name(TUNING_EXPERIMENT).experiment_id])
            trials = [r for r in runs if r.data.tags.get("run_kind") == "tuning_trial"]
            self.assertEqual(sorted(r.data.tags["pruned"] for r in trials), ["false"] * 4 + ["true"] * 2)
            self.assertEqual(client.get_run(parent).data.params["search"], "optuna")
            for run in trials:
                if run.data.tags["pruned"] == "true":
                    self.assertEqual(run.data.tags["best"], "false")


if __name__ == "__main__":
    unittest.main()
