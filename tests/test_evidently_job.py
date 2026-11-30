"""Evidently monitoring: the frames, the report job and the UI sync. The Evidently-dependent tests need the tools image."""

import datetime
import importlib.util
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

from sepsis_warning.monitoring import evidently_frames as frames
from sepsis_warning.monitoring import evidently_job as job

HAVE_EVIDENTLY = importlib.util.find_spec("evidently") is not None
HAVE_PARQUET = importlib.util.find_spec("pyarrow") is not None


def records(rng, count, shift=0.0, bundle="a" * 64, missing_rate=0.2, tag=""):
    rows = []
    for i in range(count):
        probability = float(np.clip(rng.beta(2, 20) + shift, 0, 1))
        rows.append({
            "record_type": "prediction", "prediction_id": f"p{tag}{shift}-{i}", "stay": f"s{i}", "hour": 5.0,
            "probability": probability, "above_threshold": probability >= 0.1, "new_alert": bool(rng.random() < 0.03 + shift),
            "alert_source": "ledger", "input_warnings": 0,
            "missing_now": [name for name in ("Lactate", "Fibrinogen") if rng.random() < missing_rate],
            "model_name": "m", "model_version": "1", "bundle_sha256": bundle[:12],
        })
    return pd.DataFrame(rows)


class FakeS3:
    def __init__(self, root: Path):
        self.root = Path(root)

    def put(self, bucket, key, data: bytes):
        path = self.root / bucket / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def list_objects_v2(self, Bucket, Prefix, ContinuationToken=None):
        base = self.root / Bucket
        keys = sorted(p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()) if base.is_dir() else []
        return {"Contents": [{"Key": k} for k in keys if k.startswith(Prefix)], "IsTruncated": False}

    def get_object(self, Bucket, Key):
        return {"Body": type("B", (), {"read": lambda self_: (self.root / Bucket / Key).read_bytes()})()}

    def download_file(self, bucket, key, filename):
        path = self.root / bucket / key
        if not path.is_file():
            error = Exception("404")
            error.response = {"Error": {"Code": "404"}}
            raise error
        shutil.copy(path, filename)

    def upload_file(self, filename, bucket, key, ExtraArgs=None):
        self.put(bucket, key, Path(filename).read_bytes())

    def keys(self, bucket, prefix=""):
        return [item["Key"] for item in self.list_objects_v2(bucket, prefix)["Contents"]]


class FramesTests(unittest.TestCase):
    def test_the_live_and_reference_frames_have_the_same_columns_and_no_identifiers(self):
        live = frames.prediction_frame(records(np.random.default_rng(0), 30))
        scored = pd.DataFrame({"probability": [0.1, 0.4], "hourly_positive": [0, 1], "alert_event": [0, 1],
                               **{name: [None, 1.0] for name in frames.DYNAMIC}})
        reference = frames.reference_frame(scored)
        self.assertEqual(list(live.columns), list(reference.columns))
        self.assertEqual(list(live.columns), frames.COLUMNS)
        for forbidden in ("stay", "patient_id", "hour", "prediction_id"):
            self.assertNotIn(forbidden, live.columns)
        self.assertEqual(reference["missing_HR"].tolist(), [1, 0])      # NaN now means missing

    def test_reference_input_warnings_count_out_of_range_readings_like_the_live_path(self):
        from sepsis_warning.data.schema import MAX_WARNINGS, REVIEW_LIMITS, WARNINGS_PER_COLUMN, range_problems

        def scored(rows, **extra):
            data = {name: [r.get(name) for r in rows] for name in frames.DYNAMIC}
            return pd.DataFrame({"probability": [0.1] * len(rows), "hourly_positive": [0] * len(rows),
                                 "alert_event": [0] * len(rows), **data, **extra}).astype({**{n: float for n in data}})

        calm = frames.reference_frame(scored([{"HR": 80.0, "Lactate": 1.0}, {"HR": 90.0}]))
        self.assertEqual(calm["input_warnings"].tolist(), [0.0, 0.0])
        odd = frames.reference_frame(scored([{"HR": 80.0}, {"HR": 400.0, "O2Sat": 20.0}, {"HR": 90.0}]))
        self.assertEqual(odd["input_warnings"].tolist(), [0.0, 2.0, 2.0])     # counted from the hour it appears, kept after
        # The same stay sent to the service gives the same count at its last hour.
        stay = scored([{"HR": 80.0}, {"HR": 400.0, "O2Sat": 20.0}, {"HR": 90.0}])
        self.assertEqual(len(range_problems(stay[list(frames.DYNAMIC)])[1]), int(odd["input_warnings"].iloc[-1]))
        # Several stays are counted separately and at most WARNINGS_PER_COLUMN per column, MAX_WARNINGS in all.
        many = scored([{"HR": 400.0}] * 5 + [{"HR": 80.0}], patient_id=["a"] * 5 + ["b"])
        self.assertEqual(frames.reference_frame(many)["input_warnings"].tolist(), [1.0, 2.0, 3.0, 3.0, 3.0, 0.0])
        wide = scored([{name: high * 10 for name, (_low, high) in REVIEW_LIMITS.items()}] * 5)
        top = frames.reference_frame(wide)["input_warnings"]
        self.assertEqual(top.iloc[-1], float(min(MAX_WARNINGS, WARNINGS_PER_COLUMN * len(REVIEW_LIMITS))))
        self.assertNotIn("patient_id", odd.columns)

    def test_missing_now_names_become_flags(self):
        live = frames.prediction_frame(pd.DataFrame([{"probability": 0.2, "above_threshold": True, "new_alert": False,
                                                      "input_warnings": 2, "missing_now": ["Lactate"]}]))
        self.assertEqual((live["missing_Lactate"][0], live["missing_HR"][0], live["input_warnings"][0], live["above_threshold"][0]), (1, 0, 2.0, 1))
        self.assertTrue(frames.prediction_frame(pd.DataFrame()).empty)


class MetricsTests(unittest.TestCase):
    def summary(self, rows=500, share=0.4, score_drifted=True, ratio=2.0):
        return {"rows": {"reference": 1000, "current": rows}, "drifted_share": share,
                "score_drift": {"value": 0.01, "drifted": score_drifted}, "alert_rate": {"ratio": ratio}}

    def test_metrics_for_the_alarm_are_published_only_with_enough_rows(self):
        names = {m["MetricName"] for m in job.cloudwatch_metrics(self.summary(), "sepsis-dev")}
        self.assertEqual(names, {"Rows", "DriftedColumnsShare", "ScoreDriftValue", "ScoreDrifted", "AlertRateRatio"})
        thin = {m["MetricName"] for m in job.cloudwatch_metrics(self.summary(rows=50), "sepsis-dev")}
        self.assertEqual(thin, {"Rows"})                 # too little data is not "ok": no drift value at all
        self.assertTrue(all(m["Dimensions"] == [{"Name": "Environment", "Value": "sepsis-dev"}] for m in job.cloudwatch_metrics(self.summary(), "sepsis-dev")))

    def test_extract_reads_the_drift_verdicts(self):
        snapshot = {"metrics": [
            {"config": {"type": "evidently:metric_v2:DriftedColumnsCount"}, "value": {"count": 2.0, "share": 0.5}},
            {"config": {"type": "evidently:metric_v2:ValueDrift", "column": "probability", "method": "K-S p_value", "threshold": 0.05}, "value": 0.001},
            {"config": {"type": "evidently:metric_v2:ValueDrift", "column": "missing_HR", "method": "Jensen-Shannon distance", "threshold": 0.1}, "value": 0.05},
        ]}
        result = job.extract(snapshot)
        self.assertEqual((result["drifted_columns"], result["drifted_share"]), (2.0, 0.5))
        self.assertTrue(result["columns"]["probability"]["drifted"])
        self.assertFalse(result["columns"]["missing_HR"]["drifted"])


class LogWindowTests(unittest.TestCase):
    def test_the_log_window_reads_the_last_days_and_picks_the_serving_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            s3 = FakeS3(Path(temp))
            now = datetime.datetime(2026, 11, 26, 3, tzinfo=datetime.UTC)
            for day, bundle in ((26, "a" * 64), (25, "a" * 64), (20, "b" * 64)):
                lines = "\n".join(json.dumps({**row, "bundle_sha256": bundle[:12]}) for row in records(np.random.default_rng(day), 5, tag=f"day{day}").to_dict("records"))
                s3.put("bkt", f"prediction-log/2026/11/{day}/09/part-1", lines.encode())
            window = job.read_log_window(s3, "bkt", 2, now)
            self.assertEqual(len(window), 10)                      # the 20th is outside the two-day window
            self.assertEqual(job.serving_bundle(window), "a" * 12)
            self.assertIsNone(job.serving_bundle(pd.DataFrame()))

    def test_a_missing_reference_says_how_to_build_it(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "monitor_reference"):
                job.load_reference(FakeS3(Path(temp)), "bkt", "c" * 64)


class MonitoringSummaryTests(unittest.TestCase):
    """The drift numbers also go to MLflow when a tracking URI is given, and a tracking problem never fails the report."""

    SUMMARY = {"rows": {"current": 250, "reference": 1000}, "drifted_share": 0.1, "drifted_columns": 2.0,
               "score_drift": {"value": 0.2, "drifted": False}, "alert_rate": {"ratio": 1.1}}

    def run_report(self, **kwargs):
        lines = []
        with mock.patch.object(job, "read_log_window", return_value=pd.DataFrame({"x": [1]})), \
                mock.patch.object(job, "serving_bundle", return_value="e9a379215aa5" + "0" * 52), \
                mock.patch.object(job, "prediction_frame", return_value=pd.DataFrame()), \
                mock.patch.object(job, "load_reference", return_value=pd.DataFrame()), \
                mock.patch.object(job, "sync_down"), mock.patch.object(job, "sync_up"), \
                mock.patch.object(job, "publish_metrics", return_value=[]), \
                mock.patch.object(job, "compare", side_effect=lambda *a, **k: (Path(a[2]).mkdir(parents=True, exist_ok=True),
                                                                              dict(self.SUMMARY))[1]):
            job.report("bucket", 1, "sepsis-dev", s3=object(), out=lines.append, **kwargs)
        return lines

    def test_without_a_tracking_uri_nothing_is_logged(self):
        with mock.patch("sepsis_warning.lifecycle.tracking.log_monitoring_summary") as log:
            self.run_report()
        log.assert_not_called()

    def test_the_summary_is_logged_with_the_full_bundle_hash(self):
        with mock.patch("sepsis_warning.lifecycle.tracking.log_monitoring_summary", return_value="run-5") as log:
            lines = self.run_report(mlflow_uri="sqlite:///x.db")
        summary, uri = log.call_args.args[0], log.call_args.args[1]
        self.assertEqual((uri, log.call_args.kwargs["bundle_sha256"]), ("sqlite:///x.db", "e9a379215aa5" + "0" * 52))
        self.assertEqual(summary["rows"]["current"], 250)
        self.assertIn("MLflow monitoring run: run-5", lines)

    def test_a_tracking_failure_is_reported_and_the_report_still_succeeds(self):
        with mock.patch("sepsis_warning.lifecycle.tracking.log_monitoring_summary", side_effect=RuntimeError("down")):
            lines = self.run_report(mlflow_uri="http://127.0.0.1:5000")
        self.assertTrue(any("not logged: RuntimeError: down" in line for line in lines))
        self.assertTrue(any(line.startswith("Evidently report:") for line in lines))

    def test_the_command_takes_the_uri_from_the_flag_or_the_environment(self):
        seen = []
        with mock.patch.object(job, "report", side_effect=lambda *a, **k: seen.append(k.get("mlflow_uri"))):
            with mock.patch.dict(os.environ, {"MLFLOW_TRACKING_URI": "sqlite:///env.db"}):
                job.main(["report", "--bucket", "b"])
                job.main(["report", "--bucket", "b", "--mlflow-uri", "sqlite:///flag.db"])
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("MLFLOW_TRACKING_URI", None)
                job.main(["report", "--bucket", "b"])
        self.assertEqual(seen, ["sqlite:///env.db", "sqlite:///flag.db", None])


@unittest.skipUnless(HAVE_EVIDENTLY and HAVE_PARQUET, "needs the tools image (evidently, pyarrow)")
class EvidentlyRunTests(unittest.TestCase):
    def test_drift_is_detected_and_the_report_and_workspace_are_written(self):
        rng = np.random.default_rng(1)
        reference = frames.prediction_frame(records(rng, 600))
        steady = frames.prediction_frame(records(rng, 400))
        shifted = frames.prediction_frame(records(rng, 400, shift=0.25, missing_rate=0.8))
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            calm = job.compare(reference, steady, temp / "calm")
            drift = job.compare(reference, shifted, temp / "drift", temp / "workspace", run_name="test run")
            self.assertTrue((temp / "drift" / "report.html").stat().st_size > 1000)
            self.assertEqual(json.loads((temp / "drift" / "metrics.json").read_text())["rows"]["current"], 400)
            self.assertGreater(drift["drifted_share"], calm["drifted_share"])
            self.assertTrue(drift["score_drift"]["drifted"])
            self.assertFalse(calm["score_drift"]["drifted"])
            self.assertTrue(any((temp / "workspace").rglob("*")))             # the UI has something to show
            from evidently.ui.workspace import Workspace
            project = Workspace(str(temp / "workspace")).search_project(job.PROJECT_NAME)[0]
            self.assertGreaterEqual(len(project.dashboard.model().panels), 3)   # not an empty dashboard

    def test_the_dashboard_panels_match_metrics_the_workspace_really_stores(self):
        from evidently.ui.workspace import Workspace

        rng = np.random.default_rng(3)
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            job.compare(frames.prediction_frame(records(rng, 300)), frames.prediction_frame(records(rng, 250, shift=0.2)),
                        temp / "out", temp / "ws", run_name="r", bundle="b" * 64)
            ws = Workspace(str(temp / "ws"))
            project = ws.search_project(job.PROJECT_NAME)[0]
            stored = [result.metric_value_location.metric.params for run_id in ws.list_runs(project.id)
                      for result in ws.get_run(project.id, run_id).metric_results.values()]
            for panel in project.dashboard.model().panels:
                for value in panel.values:
                    # A panel shows data only if some stored metric has its type and every label it asks for. The drifted-columns
                    # count is a metric with two values, so its labels (share, count) are the ones Evidently adds itself.
                    labels = {k: v for k, v in value.metric_labels.items() if k != "value_type"}
                    self.assertTrue(any(p.get("type") == value.metric and labels.items() <= p.items() for p in stored),
                                    (panel.title, value.metric, value.metric_labels))
            self.assertIn("evidently:metric_v2:RowCount", {p["type"] for p in stored})
            self.assertIn("probability", {p.get("column") for p in stored if p["type"].endswith("ValueDrift")})
            self.assertEqual(sorted(panel.title for panel in project.dashboard.model().panels),
                             sorted(panel.title for panel in job.dashboard_panels()))

    def test_an_older_workspace_gets_the_new_panels_once(self):
        from evidently.ui.workspace import Workspace

        rng = np.random.default_rng(4)
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            ws = Workspace.create(str(temp / "ws"))
            project = ws.create_project(job.PROJECT_NAME)
            old = job.dashboard_panels()[:2] + job.dashboard_panels()[4:5]     # what the first version created
            for panel in old:
                project.dashboard.add_panel(panel)
            project.save()
            titles = lambda: sorted(p.title for p in Workspace(str(temp / "ws")).search_project(job.PROJECT_NAME)[0]  # noqa: E731
                                    .dashboard.model().panels)
            self.assertEqual(len(titles()), 3)
            for _ in range(2):                          # a second run changes nothing
                job.compare(frames.prediction_frame(records(rng, 300)), frames.prediction_frame(records(rng, 250)),
                            temp / "out", temp / "ws", run_name="r")
                self.assertEqual(titles(), sorted(p.title for p in job.dashboard_panels()))
            self.assertEqual(len(titles()), len(set(titles())))
            self.assertIn("Rows analyzed (latest run)", titles())

    def test_each_run_is_tagged_and_described_without_identifiers(self):
        from evidently.ui.workspace import Workspace

        rng = np.random.default_rng(5)
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            summary = job.compare(frames.prediction_frame(records(rng, 600)),
                                  frames.prediction_frame(records(rng, 400, shift=0.25, missing_rate=0.8)),
                                  temp / "out", temp / "ws", run_name="r", bundle="c" * 64)
            ws = Workspace(str(temp / "ws"))
            project = ws.search_project(job.PROJECT_NAME)[0]
            run = ws.get_run(project.id, ws.list_runs(project.id)[0])
            verdict = "detected" if summary["drifted_share"] >= summary["drift_share_limit"] else "none"
            self.assertEqual(run.tags, ["bundle:" + "c" * 12, f"drift:{verdict}"])
            self.assertEqual(set(run.metadata), {"rows_current", "rows_reference", "alert_rate_ratio", "score_drift_value",
                                                 "drifted_share"})
            self.assertEqual((run.metadata["rows_current"], run.metadata["rows_reference"]), ("400", "600"))
            self.assertAlmostEqual(float(run.metadata["drifted_share"]), summary["drifted_share"], places=5)
            text = json.dumps([run.tags, run.metadata])
            for forbidden in ("stay", "patient", "hour", "prediction_id"):
                self.assertNotIn(forbidden, text)

    def test_snapshot_labels_say_none_when_nothing_drifted(self):
        summary = {"drifted_share": 0.1, "drift_share_limit": 0.5, "rows": {"current": 300, "reference": 500},
                   "alert_rate": {"ratio": None}, "score_drift": None}
        self.assertEqual(job.snapshot_labels(summary, "d" * 64),
                         (["bundle:" + "d" * 12, "drift:none"], {"rows_current": "300", "rows_reference": "500", "drifted_share": "0.1"}))

    def test_the_whole_report_job_against_a_fake_bucket_publishes_metrics(self):
        rng = np.random.default_rng(2)
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            s3, now = FakeS3(temp / "s3"), datetime.datetime(2026, 11, 26, 3, tzinfo=datetime.UTC)
            lines = "\n".join(json.dumps(row) for row in records(rng, 300, shift=0.2, missing_rate=0.7).to_dict("records"))
            s3.put("bkt", "prediction-log/2026/11/26/09/part-1", lines.encode())
            reference_path = temp / "reference.parquet"
            frames.prediction_frame(records(rng, 600)).to_parquet(reference_path)
            s3.put("bkt", f"monitoring/evidently/{'a' * 12}/reference.parquet", reference_path.read_bytes())
            sent = []
            cloudwatch = type("Cw", (), {"put_metric_data": lambda self, **kw: sent.append(kw)})()
            summary = job.report("bkt", 1, "sepsis-dev", now=now, s3=s3, cloudwatch=cloudwatch, out=lambda *_: None)
            self.assertEqual(summary["bundle"], "a" * 12)
            self.assertEqual(sent[0]["Namespace"], "SepsisWarning/Evidently")
            keys = [k for k in s3.keys("bkt", "reports/monitoring/")]
            self.assertTrue(any(k.endswith("report.html") for k in keys) and any(k.endswith("metrics.json") for k in keys))
            self.assertTrue(s3.keys("bkt", "monitoring/evidently/workspace/"))      # the UI reads this


class UiTests(unittest.TestCase):
    def test_the_ui_serves_the_workspace_and_refreshes_it_until_stopped(self):
        started = []

        class Process:
            def __init__(self, cmd):
                started.append(cmd)
                self.running = True

            def poll(self):
                return None if self.running else 0

            def terminate(self):
                self.running = False

            def wait(self):
                return 0

        with tempfile.TemporaryDirectory() as temp:
            s3 = FakeS3(Path(temp))
            s3.put("bkt", "monitoring/evidently/workspace/project/snapshot.json", b"{}")
            ticks = iter([False, False, True])
            code = job.ui("bkt", 8000, every=1, s3=s3, popen=Process, sleep=lambda _: None, stop=lambda: next(ticks))
        self.assertEqual(code, 0)
        self.assertEqual(started[0][:2], ["evidently", "ui"])
        self.assertIn("--host", started[0])
        self.assertEqual(started[0][started[0].index("--port") + 1], "8000")

    def test_the_ui_restarts_when_a_refresh_brings_a_new_project(self):
        started = []

        class Process:
            def __init__(self, cmd):
                started.append(cmd)
                self.running = True

            def poll(self):
                return None if self.running else 0

            def terminate(self):
                self.running = False

            def wait(self):
                return 0

        with tempfile.TemporaryDirectory() as temp:
            s3 = FakeS3(Path(temp))
            ticks = iter([False, False, False, True])
            added = []

            def sleep(_):
                if not added:
                    added.append(True)
                    s3.put("bkt", "monitoring/evidently/workspace/project/snapshot.json", b"{}")

            job.ui("bkt", 8000, every=1, s3=s3, popen=Process, sleep=sleep, stop=lambda: next(ticks))
        self.assertEqual(len(started), 2)


if __name__ == "__main__":
    unittest.main()
