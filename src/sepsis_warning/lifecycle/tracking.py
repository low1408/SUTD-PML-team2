"""Run metadata for reproducible experiments, with optional MLflow logging (L01).

``run_metadata`` always works with the base install and is written next to every
``train``/``demo`` run as ``run_metadata.json``. ``log_run`` needs the optional
``tracking`` extra (``pip install -e .[tracking]``) and logs a *selection* run:
one parent run with the data, split and code fingerprints, and one nested run
per candidate model with its validation metrics and, where the model records
one, its training-loss curve. Only aggregate files from an allow-list are
logged: never patient records, patient-level predictions, replay reports or
model files. Held-out test results are left out of selection runs.

Use a SQLite store (``sqlite:///artifacts/mlflow.db``). MLflow 3 refuses the
old ``file:`` store, and the model registry (``registry.py``) needs a database.
Artifacts are kept next to the database, inside the Git-ignored ``artifacts/``.
On AWS, the team's SageMaker AI MLflow App (serverless; its ARN is the
tracking URI) is also accepted; it needs the ``sagemaker`` extra.
"""

import contextlib
import hashlib
import importlib.metadata
import importlib.util
import ipaddress
import json
import math
import os
import platform
import re
import subprocess
import sys
import warnings
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd

PACKAGES = ["numpy", "pandas", "scipy", "scikit-learn", "joblib", "pyarrow"]

# Aggregate outputs only. held_out_predictions.csv, split_manifest.csv,
# replay.html and model.joblib are patient-level or executable and stay local.
# metrics.json is logged as selection_metrics.json, without held-out results.
LOGGABLE_ARTIFACTS = {"config.json", "selection_metrics.json", "validation_models.csv",
                      "run_metadata.json", "candidate_details.json", "manifest.json",
                      "extreme_value_review_train.csv",
                      # Grouped permutation importance (measurement groups, no stay ids) and the validation threshold
                      # sweep (one aggregate row per threshold) of the selected model.
                      "feature_importance.csv", "validation_threshold_sweep.csv"}
# Files that must never reach MLflow, by name: stay-level, split membership or executable. Tests assert this list.
NEVER_LOGGED = frozenset({"held_out_predictions.csv", "validation_scores.csv", "validation_predictions.csv",
                          "split_manifest.csv", "replay.html", "model.joblib", "fig_failure_examples.png"})
# `model-report` output that is aggregate and may be attached to the run it describes. fig_failure_examples.png shows
# individual stays and is deliberately not here.
SELECTION_REPORT_FILES = ("metrics_table.md", "metrics_table.csv", "subgroup_table.md", "subgroup_table.csv",
                          "feature_importance.md", "fig_pr_curves.png", "fig_calibration.png", "fig_feature_importance.png")
EVALUATION_REPORT_FILES = ("test_metrics_table.md", "test_metrics_table.csv")
RUN_POINTER = "mlflow_run.json"
DEFAULT_TRACKING_URI = "sqlite:///artifacts/mlflow.db"
SELECTION_EXPERIMENT = "sepsis-warning-selection"
TUNING_EXPERIMENT = "sepsis-warning-tuning"
EVALUATION_EXPERIMENT_NAME = "sepsis-warning-evaluation"
MONITORING_EXPERIMENT = "sepsis-warning-monitoring"
RESOURCES_EXPERIMENT = "sepsis-warning-resources"
# Shown as the experiment description in the MLflow UI, and a guard on what each experiment may hold.
EXPERIMENT_DESCRIPTIONS = {
    TUNING_EXPERIMENT: (
        "Hyperparameter search. Cross-validation on the TRAINING split only (stays kept whole in a fold); the calibration, "
        "validation and test splits are never read. One parent run per search, one nested run per configuration."),
    SELECTION_EXPERIMENT: (
        "Model selection and registration. Candidate models are fitted on the training split, calibrated on the calibration "
        "split and compared on the VALIDATION split only. Aggregate files only; no held-out test results, no patient rows."),
    EVALUATION_EXPERIMENT_NAME: (
        "Frozen evaluation. Each registered model version is scored ONCE on the internal test split and on hospital B "
        "(external test). Aggregate metrics only; patient-level predictions stay local and are never logged."),
    MONITORING_EXPERIMENT: (
        "Aggregate drift summaries of the serving prediction log against the model's reference (rows, drifted share, score "
        "drift, alert-rate ratio). No patient rows."),
    RESOURCES_EXPERIMENT: (
        "CPU and memory of long steps (training), sampled by MLflow system metrics while the step runs, with peak figures "
        "at the end. Numbers about the machine only; no patient rows, no model files."),
}
# Aggregate files from `tune`: scores per configuration, never patient-level rows.
TUNING_ARTIFACTS = ("tuning_results.csv", "tuning_best.json", "tuned_models.toml")
# Aggregate CSV tables that are also logged as MLflow tables (sortable and filterable in the UI), beside the file itself.
# One row per model, per group or per configuration: never stay-level rows, so the NEVER_LOGGED files cannot be among them.
TABLE_FILES = frozenset({"tuning_results.csv", "validation_models.csv", "metrics_table.csv", "subgroup_table.csv",
                         "test_metrics_table.csv"})
MAX_TABLE_ROWS = 2000

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def package_versions(names=tuple(PACKAGES)) -> dict:
    versions = {}
    for name in names:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def git_commit(root: Path | None = None) -> str | None:
    """Current commit, or None outside a Git checkout. Never raises."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, timeout=10, check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip() or None


def split_evidence(summary_path: Path, seed: int) -> dict:
    """Seed and hashes from Edwin's ``splits.csv.summary.json``; refuse a seed mismatch."""
    summary_path = Path(summary_path)
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    for key in ("seed", "splits_csv_sha256", "source_parquet_sha256"):
        if key not in summary:
            raise ValueError(f"{summary_path} has no '{key}'; regenerate it with the `split` command")
    if int(summary["seed"]) != int(seed):
        raise ValueError(
            f"run seed {seed} does not match split seed {summary['seed']} in {summary_path}; "
            "the logged split would not describe this run"
        )
    return {
        "split_seed": int(summary["seed"]),
        "splits_csv_sha256": summary["splits_csv_sha256"],
        "source_parquet_sha256": summary["source_parquet_sha256"],
        "split_unit": summary.get("unit"),
        "split_counts": summary.get("counts"),
        "splits_summary_sha256": _sha256(summary_path),
    }


def dvc_evidence(lock_path: Path) -> dict:
    """Output hashes from ``dvc.lock`` (``{stage: {path: md5}}``). Needs PyYAML, which DVC installs."""
    lock_path = Path(lock_path)
    try:
        import yaml
    except ImportError as error:
        raise RuntimeError("reading dvc.lock needs PyYAML; install the DVC extra first") from error
    lock = yaml.safe_load(lock_path.read_text(encoding="utf-8")) or {}
    stages = lock.get("stages")
    if not isinstance(stages, dict) or not stages:
        raise ValueError(f"{lock_path} has no stages")
    hashes = {}
    for stage, entry in stages.items():
        outs = {}
        for out in (entry or {}).get("outs", []) or []:
            digest = out.get("md5") or out.get("hash")
            if out.get("path") and digest:
                outs[out["path"]] = digest
        if outs:
            hashes[stage] = outs
    if not hashes:
        raise ValueError(f"{lock_path} lists no output hashes")
    return {"dvc_lock_sha256": _sha256(lock_path), "dvc_outputs": hashes}


def run_metadata(
    seed: int,
    *,
    synthetic: bool,
    window: int,
    budget: float,
    cooldown: int,
    feature_columns: list[str],
    splits_summary: Path | None = None,
    dvc_lock: Path | None = None,
    repo_root: Path | None = None,
) -> dict:
    """Everything needed to say which data, split, code and settings produced a run."""
    metadata = {
        "seed": int(seed),
        "data_mode": "synthetic_fixture" if synthetic else "physionet",
        "window_hours": int(window),
        "alarm_budget": float(budget),
        "cooldown_hours": int(cooldown),
        "feature_count": len(feature_columns),
        "feature_columns_sha256": hashlib.sha256("\n".join(feature_columns).encode()).hexdigest(),
        "git_commit": git_commit(repo_root) or os.environ.get("SEPSIS_GIT_COMMIT") or None,
        "python": platform.python_version(),
        "packages": package_versions(),
    }
    if splits_summary is not None:
        metadata.update(split_evidence(splits_summary, seed))
    if dvc_lock is not None:
        metadata.update(dvc_evidence(dvc_lock))
    return metadata


# The team's SageMaker AI MLflow App (serverless, in the team's own AWS account):
# arn:aws:sagemaker:<region>:<account>:mlflow-app/<id>. Needs the sagemaker-mlflow plugin.
MLFLOW_APP_ARN = re.compile(r"^arn:aws[a-z-]*:sagemaker:[a-z0-9-]+:\d{12}:mlflow-app/[A-Za-z0-9-]+$")


def is_mlflow_app(uri: str) -> bool:
    return bool(MLFLOW_APP_ARN.match(uri or ""))


def is_project_server(uri: str) -> bool:
    """The team's own MLflow server on ECS: an http(s) URL on a private name or address.

    Its Cloud Map name ends in ``.local`` and it only accepts connections from inside the project's VPC (or from
    addresses opened with the power workflow), so it is part of the project, not another hosted service. A person
    on a laptop can name extra hosts they were given in ``SEPSIS_MLFLOW_HOSTS`` (comma separated).
    """
    parsed = urlparse(uri or "")
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    if host in LOCAL_HOSTS:
        return False   # localhost servers are handled (and allowed) separately: they are not shared
    extra = {h.strip().lower() for h in os.environ.get("SEPSIS_MLFLOW_HOSTS", "").split(",") if h.strip()}
    if host in extra or host.endswith(".local"):
        return True
    try:
        return ipaddress.ip_address(host).is_private
    except ValueError:
        return False


def check_tracking_uri(uri: str) -> str:
    """Allow local stores, localhost servers, the team's SageMaker MLflow App and its MLflow server on ECS.

    Anything else (another hosted MLflow, a remote server) needs team approval first.
    """
    if is_mlflow_app(uri) or is_project_server(uri):
        return uri
    parsed = urlparse(uri)
    # MLflow reads bare "databricks"/"databricks-uc" as a hosted workspace, not a folder.
    if parsed.scheme == "" and (uri.lower().startswith("databricks") or uri.lower() == "uc"):
        raise ValueError(f"tracking URI {uri!r} is a hosted MLflow workspace; that needs team approval first")
    if parsed.scheme in ("", "file", "sqlite"):
        return uri
    if parsed.scheme in ("http", "https") and parsed.hostname in LOCAL_HOSTS:
        return uri
    raise ValueError(
        f"tracking URI {uri!r} is not local; a shared or cloud MLflow server needs team approval first"
    )


def _flat_params(metadata: dict) -> dict:
    params = {}
    for key, value in metadata.items():
        if isinstance(value, dict):
            continue
        params[key] = "" if value is None else str(value)[:500]
    for name, version in metadata.get("packages", {}).items():
        params[f"package.{name}"] = str(version)
    return params


def _numeric(values: dict, prefix: str) -> dict:
    """Finite numbers only, with a prefix; booleans and None are skipped."""
    flat = {}
    for key, value in values.items():
        if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
            flat[f"{prefix}{key}"] = float(value)
    return flat


def artifact_root(tracking_uri: str) -> str | None:
    """Folder for run artifacts: next to a SQLite database, else the store's default.

    MLflow otherwise writes artifacts to ``./mlruns`` in the current folder,
    which is not Git-ignored at the repository root.
    """
    parsed = urlparse(tracking_uri)
    if parsed.scheme != "sqlite":
        return None
    database = Path(tracking_uri[len("sqlite:///"):])
    return (database.parent / "mlartifacts").resolve().as_uri()


def prepare_store(tracking_uri: str, experiment: str, mlflow_module):
    """Point MLflow at the store; a local store keeps its artifacts next to the database.

    An MLflow App stores artifacts in its own S3 location, so nothing is set for it.
    """
    check_tracking_uri(tracking_uri)
    if is_mlflow_app(tracking_uri):
        _require_sagemaker_plugin()
    if urlparse(tracking_uri).scheme == "sqlite":
        Path(tracking_uri[len("sqlite:///"):]).parent.mkdir(parents=True, exist_ok=True)
    mlflow_module.set_tracking_uri(tracking_uri)
    if hasattr(mlflow_module, "set_registry_uri"):
        mlflow_module.set_registry_uri(tracking_uri)
    root = artifact_root(tracking_uri)
    if root and hasattr(mlflow_module, "get_experiment_by_name") and \
            mlflow_module.get_experiment_by_name(experiment) is None:
        mlflow_module.create_experiment(experiment, artifact_location=root)
    mlflow_module.set_experiment(experiment)
    _describe_experiment(experiment, mlflow_module)


def _describe_experiment(experiment: str, mlflow_module) -> None:
    """Give a project experiment its description once, when it has none. A store that cannot take it is left as is."""
    text = EXPERIMENT_DESCRIPTIONS.get(experiment)
    if not text or not hasattr(mlflow_module, "set_experiment_tag") or not hasattr(mlflow_module, "get_experiment_by_name"):
        return
    try:
        found = mlflow_module.get_experiment_by_name(experiment)
        if found is None or (getattr(found, "tags", None) or {}).get("mlflow.note.content"):
            return
        mlflow_module.set_experiment_tag("mlflow.note.content", text)
        mlflow_module.set_experiment_tag("research_only", "true")
    except Exception:  # noqa: BLE001  a description is a convenience, never a reason to stop a run
        return


def split_dataset_spec(name: str, context: str, *, stays: int | None, hours: int | None, data_mode: str,
                       source_parquet_sha256: str | None = None, splits_csv_sha256: str | None = None,
                       source: str | None = None) -> dict:
    """A split described by counts and hashes only, for ``log_datasets``."""
    return {"name": name, "context": context, "stays": stays, "hours": hours, "data_mode": data_mode,
            "source_parquet_sha256": source_parquet_sha256 or "", "splits_csv_sha256": splits_csv_sha256 or "",
            "source": source}


def log_datasets(mlflow_module, specs: list[dict]) -> int:
    """Record each split in the run's Datasets column: name, stay and hour counts, data mode and the data hashes.

    The dataset behind each entry is a one-row summary table, never patient rows. Returns how many were logged; a store
    or an MLflow without dataset inputs simply gets none.
    """
    if not hasattr(mlflow_module, "log_input"):
        return 0
    try:
        from mlflow.data import from_pandas
    except ImportError:
        return 0
    logged = 0
    for spec in specs:
        stays, hours = spec.get("stays"), spec.get("hours")
        if stays is None and hours is None:
            continue
        table = pd.DataFrame([{"split": spec["name"], "stays": float(stays or 0), "hours": float(hours or 0),
                               "data_mode": spec["data_mode"]}])
        digest = hashlib.sha256("|".join(str(spec.get(key)) for key in (
            "name", "stays", "hours", "data_mode", "source_parquet_sha256", "splits_csv_sha256")).encode()).hexdigest()[:16]
        source = spec.get("source") or f"file:///sepsis-warning/splits/{spec['name']}"
        tags = {"stays": str(stays), "hours": str(hours), "data_mode": spec["data_mode"],
                "source_parquet_sha256": spec["source_parquet_sha256"], "splits_csv_sha256": spec["splits_csv_sha256"]}
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)   # "source can be interpreted in multiple ways": a file URI
                dataset = from_pandas(table, source=source, name=spec["name"], digest=digest)
            mlflow_module.log_input(dataset, context=spec["context"], tags={k: v for k, v in tags.items() if v})
            logged += 1
        except Exception:  # noqa: BLE001  lineage is an extra; a store that rejects it must not fail the run
            continue
    return logged


def write_run_pointer(directory: Path, run_id: str, kind: str) -> None:
    """Remember the MLflow run of a local folder, so `model-report` can attach its aggregate files. Not logged anywhere."""
    (Path(directory) / RUN_POINTER).write_text(json.dumps({"run_id": run_id, "kind": kind}) + "\n", encoding="utf-8")


def read_run_pointer(directory: Path, kind: str) -> str:
    path = Path(directory) / RUN_POINTER
    if not path.is_file():
        raise ValueError(f"{directory} has no {RUN_POINTER}: run it with --mlflow-uri first so its MLflow run is known")
    found = json.loads(path.read_text(encoding="utf-8"))
    if found.get("kind") != kind:
        raise ValueError(f"{path} belongs to a {found.get('kind')} run, not a {kind} run")
    return str(found["run_id"])


def log_report_artifacts(report_dir: Path, tracking_uri: str, run_id: str, files: tuple[str, ...],
                         mlflow_module=None) -> list[str]:
    """Attach the aggregate ``model-report`` files named in ``files`` to an existing run, under ``model-report/``.

    Only names from the allow-lists (``SELECTION_REPORT_FILES``, ``EVALUATION_REPORT_FILES``) are accepted, so the stay-level
    failure figure and anything else in the folder can never be attached by accident.
    """
    allowed = set(SELECTION_REPORT_FILES) | set(EVALUATION_REPORT_FILES)
    unknown = [name for name in files if name not in allowed or name in NEVER_LOGGED]
    if unknown:
        raise ValueError(f"not an aggregate report file: {', '.join(unknown)}")
    check_tracking_uri(tracking_uri)
    if mlflow_module is None:
        mlflow_module = require_mlflow()
    present = [name for name in files if (Path(report_dir) / name).is_file()]
    if present:
        mlflow_module.set_tracking_uri(tracking_uri)
        with mlflow_module.start_run(run_id=run_id):
            for name in present:
                mlflow_module.log_artifact(str(Path(report_dir) / name), artifact_path="model-report")
            for name in present:
                if name in TABLE_FILES:
                    log_csv_table(mlflow_module, Path(report_dir) / name, "model-report/tables")
    return present


def log_monitoring_summary(summary: dict, tracking_uri: str, bundle_sha256: str = "", mlflow_module=None) -> str:
    """Log one drift report's aggregate numbers (rows, drifted share, score drift, alert-rate ratio, bundle) as a run.

    ``summary`` is the ``metrics.json`` the Evidently job writes. Nothing patient-level is in it.
    """
    check_tracking_uri(tracking_uri)
    if mlflow_module is None:
        mlflow_module = require_mlflow()
    score = summary.get("score_drift") or {}
    values = {"rows_current": (summary.get("rows") or {}).get("current"),
              "rows_reference": (summary.get("rows") or {}).get("reference"),
              "drifted_share": summary.get("drifted_share"), "drifted_columns": summary.get("drifted_columns"),
              "score_drift_value": score.get("value"),
              "alert_rate_ratio": (summary.get("alert_rate") or {}).get("ratio")}
    bundle = bundle_sha256 or str(summary.get("bundle") or "")
    prepare_store(tracking_uri, MONITORING_EXPERIMENT, mlflow_module)
    with mlflow_module.start_run(run_name=f"drift-{bundle[:12] or 'unknown'}") as run:
        mlflow_module.set_tags({"run_kind": "monitoring", "bundle_sha256": bundle, "research_only": "true",
                                "score_drift_detected": str(bool(score.get("drifted"))).lower()})
        mlflow_module.log_metrics(_numeric(values, ""))
        return run.info.run_id


def _require_sagemaker_plugin():
    try:
        import sagemaker_mlflow  # noqa: F401  # pylint: disable=unused-import
    except ImportError as error:
        raise RuntimeError(
            "an MLflow App URI needs the sagemaker-mlflow plugin; run `pip install -e .[sagemaker]`"
        ) from error


def log_csv_table(mlflow_module, path: Path, artifact_dir: str) -> bool:
    """Log an allow-listed aggregate CSV as an MLflow table on the active run, under ``<artifact_dir>/<name>.json``.

    The UI shows a table sortable and filterable, and ``mlflow.load_table`` reads it back across runs. The plain file is
    still attached by the caller. Only names in ``TABLE_FILES`` are accepted (a stay-level file never is), a table over
    ``MAX_TABLE_ROWS`` rows is skipped, and a logging problem is printed and ignored. Returns whether a table was logged.
    """
    path = Path(path)
    if path.name in NEVER_LOGGED or path.name not in TABLE_FILES:
        raise ValueError(f"not an aggregate table: {path.name}")
    try:
        frame = pd.read_csv(path)
        if frame.empty or len(frame) > MAX_TABLE_ROWS:
            return False
        mlflow_module.log_table(data=frame, artifact_file=f"{artifact_dir.strip('/')}/{path.stem}.json")
        return True
    except Exception as error:  # noqa: BLE001 - a table is a convenience; the file is already attached
        print(f"MLflow table {path.name} not logged: {type(error).__name__}: {error}", flush=True)
        return False


def _log_trial_run(mlflow_module, trial: dict, is_best: bool) -> str:
    """One nested run for one configuration tried: its parameters and cross-validation scores. Returns the run id."""
    with mlflow_module.start_run(run_name=f"{trial['model']}-{trial['trial']}", nested=True) as child:
        mlflow_module.set_tags({"model": trial["model"], "run_kind": "tuning_trial",
                                "reference": str(bool(trial["is_reference"])).lower(),
                                "best": str(is_best).lower(),
                                "pruned": str(bool(trial.get("pruned", False))).lower()})
        mlflow_module.log_params({f"param.{key}": str(value)[:250]
                                  for key, value in json.loads(trial["params"]).items()})
        mlflow_module.log_metrics(_numeric({key: trial[key] for key in
                                           ("cv_ap_mean", "cv_ap_std", "cv_auroc_mean", "cv_auroc_std",
                                            "folds_scored", "fit_seconds")}, ""))
        return child.info.run_id


def _log_model_best(mlflow_module, model: str, best: dict) -> None:
    mlflow_module.log_metrics({f"best.{model}.cv_ap_mean": best["cv_ap_mean"],
                               f"reference.{model}.cv_ap_mean": best["reference_cv_ap_mean"],
                               f"gain.{model}.cv_ap": best["ap_gain_over_reference"]})


def _log_tuning_footer(mlflow_module, output_dir: Path, summary: dict) -> None:
    """Hashes, the dataset summary and the aggregate files of a finished search, on the open parent run."""
    mlflow_module.log_params({key: summary.get(key, "") for key in ("models_config_sha256", "space_sha256")})
    log_datasets(mlflow_module, [split_dataset_spec(
        "train", "tuning", stays=summary.get("stays_used"), hours=summary.get("hours_used"),
        data_mode=str(summary.get("data", "")), source_parquet_sha256=summary.get("source_parquet_sha256"),
        splits_csv_sha256=summary.get("splits_csv_sha256"))])
    for name in TUNING_ARTIFACTS:
        if (output_dir / name).exists():
            mlflow_module.log_artifact(str(output_dir / name))
    if (output_dir / "tuning_results.csv").exists():
        log_csv_table(mlflow_module, output_dir / "tuning_results.csv", "tables")


def log_tuning(output_dir: Path, tracking_uri: str, experiment: str = TUNING_EXPERIMENT,
               mlflow_module=None) -> str:
    """Log a finished ``tune`` directory: one parent run, one nested run per configuration tried.

    Each trial run holds its parameters and cross-validation scores, so MLflow's
    compare view shows the whole search. Returns the parent run id. Only
    training-split cross-validation numbers exist here; nothing from the
    calibration, validation or test splits. ``tune`` itself uses ``TuningRunLog``
    to write the same runs while the search is going; this function does it after the fact.
    """
    output_dir = Path(output_dir)
    check_tracking_uri(tracking_uri)
    if mlflow_module is None:
        mlflow_module = require_mlflow()
    summary = json.loads((output_dir / "tuning_best.json").read_text(encoding="utf-8"))
    trials = [json.loads(line) for line in
              pd.read_csv(output_dir / "tuning_results.csv").to_json(orient="records", lines=True).splitlines()]
    prepare_store(tracking_uri, experiment, mlflow_module)
    with mlflow_module.start_run(run_name="tune") as run:
        mlflow_module.set_tags({"run_kind": "tuning", "research_only": "true",
                                "selection_metric": summary["selection_metric"]})
        mlflow_module.log_params({
            "folds": summary["folds"], "trials_per_model": summary["trials_per_model"], "seed": summary["seed"],
            "stays_used": summary["stays_used"], "window_hours": summary["window_hours"],
            "search": summary.get("search", "random"),
        })
        for model, best in summary["models"].items():
            _log_model_best(mlflow_module, model, best)
        _log_tuning_footer(mlflow_module, output_dir, summary)
        for trial in trials:
            _log_trial_run(mlflow_module, trial, summary["models"][trial["model"]]["trial"] == trial["trial"])
        return run.info.run_id


# ---------------------------------------------------------------- live tuning log and resource figures
SYSTEM_PEAKS = {
    "system/cpu_utilization_percentage": ("peak.cpu_percent", "mean.cpu_percent"),
    "system/system_memory_usage_megabytes": ("peak.system_memory_mb", ""),
    "system/system_memory_usage_percentage": ("peak.system_memory_percent", ""),
}


def system_metrics_available() -> bool:
    """MLflow samples CPU and memory only when ``psutil`` is installed (the ``tracking`` extra brings it)."""
    return importlib.util.find_spec("psutil") is not None


def _cgroup_mb(paths) -> float | None:
    for path in paths:
        try:
            text = Path(path).read_text(encoding="utf-8").strip()
        except OSError:
            continue
        # "max", or a huge number, means no limit was set
        return int(text) / 1048576 if text.isdigit() and int(text) < 2 ** 60 else None
    return None


def peak_usage() -> dict[str, float]:
    """Peak memory in MB that this process and its finished child processes reached, and the container's own limit.

    From the operating system's own counters, so it needs no sampling: the largest resident set of this process, of the
    largest worker it has finished, and the container's memory limit and peak where the cgroup files exist (Linux). A
    figure that cannot be read is left out.
    """
    figures: dict[str, float] = {}
    try:
        import resource

        scale = 1048576 if sys.platform == "darwin" else 1024    # ru_maxrss is bytes on macOS, kilobytes on Linux
        figures["peak.process_rss_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / scale
        figures["peak.largest_child_rss_mb"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / scale
    except (ImportError, OSError, ValueError):   # Windows has no resource module
        pass
    for key, paths in (("container.memory_limit_mb", ("/sys/fs/cgroup/memory.max",
                                                      "/sys/fs/cgroup/memory/memory.limit_in_bytes")),
                       ("peak.container_memory_mb", ("/sys/fs/cgroup/memory.peak",
                                                     "/sys/fs/cgroup/memory/memory.max_usage_in_bytes"))):
        value = _cgroup_mb(paths)
        if value is not None:
            figures[key] = value
    return figures


def summarise_system_metrics(mlflow_module, run_id: str) -> dict[str, float]:
    """Peak (and mean CPU) from the sampled series of a finished run, logged back onto it. Never raises."""
    summary: dict[str, float] = {}
    try:
        client = mlflow_module.tracking.MlflowClient()
        for series, (peak, mean) in SYSTEM_PEAKS.items():
            values = [point.value for point in client.get_metric_history(run_id, series)]
            if values:
                summary[peak] = max(values)
                if mean:
                    summary[mean] = sum(values) / len(values)
        for key, value in summary.items():
            client.log_metric(run_id, key, value)
    except Exception as error:  # noqa: BLE001 - a missing figure is better than a failed step
        print(f"MLflow system-metric summary not logged: {type(error).__name__}: {error}", flush=True)
    return summary


def _pipeline_tags() -> dict[str, str]:
    tags = {}
    if os.environ.get("SEPSIS_PIPELINE_RUN"):
        tags["pipeline_run"] = os.environ["SEPSIS_PIPELINE_RUN"]
    if os.environ.get("SEPSIS_GIT_COMMIT"):
        tags["git_commit"] = os.environ["SEPSIS_GIT_COMMIT"]
    return tags


class TuningRunLog:
    """The tuning run in MLflow, written while the search runs, so a running step can be watched and a lost step leaves its trials.

    Same runs as ``log_tuning``: one ``tune`` parent run, one nested run per configuration tried. Each trial appears when
    its cross-validation finishes; the winner's ``best`` tag is set when its model's search is done. The parent run also
    carries MLflow's system metrics (CPU and memory over time) and peak figures at the end. A problem with the tracking
    store is printed once and the logging stops; it never stops the search.
    """

    def __init__(self, tracking_uri: str, experiment: str = TUNING_EXPERIMENT, mlflow_module=None,
                 system_metrics: bool = True):
        check_tracking_uri(tracking_uri)
        self.uri, self.experiment = tracking_uri, experiment
        self.mlflow = mlflow_module if mlflow_module is not None else require_mlflow()
        self.system_metrics = bool(system_metrics) and system_metrics_available()
        self.run_id: str | None = None
        self.broken = False
        self._trials: dict[str, list[tuple[int, str]]] = {}

    def _guard(self, what: str, action):
        if self.broken:
            return None
        try:
            return action()
        except Exception as error:  # noqa: BLE001 - tracking must not stop the search
            self.broken = True
            print(f"MLflow tuning log stopped ({what}): {type(error).__name__}: {error}", flush=True)
            with contextlib.suppress(Exception):
                self.mlflow.end_run("FAILED")
            return None

    def start(self, meta: dict) -> None:
        def go():
            prepare_store(self.uri, self.experiment, self.mlflow)
            run = self.mlflow.start_run(run_name="tune", log_system_metrics=self.system_metrics)
            self.run_id = run.info.run_id
            self.mlflow.set_tags({"run_kind": "tuning", "research_only": "true", "selection_metric": "cv_ap_mean",
                                  "logged": "live", "system_metrics": str(self.system_metrics).lower(),
                                  **_pipeline_tags()})
            self.mlflow.log_params({"folds": meta["folds"], "trials_per_model": meta["trials_per_model"],
                                    "seed": meta["seed"], "stays_used": meta["stays_used"],
                                    "window_hours": meta["window_hours"], "search": meta.get("search", "random")})
        self._guard("start", go)

    def trial(self, row: dict) -> None:
        def go():
            run_id = _log_trial_run(self.mlflow, row, False)
            self._trials.setdefault(row["model"], []).append((int(row["trial"]), run_id))
        self._guard("trial", go)

    def model_done(self, model: str, best: dict) -> None:
        def go():
            _log_model_best(self.mlflow, model, best)
            client = self.mlflow.tracking.MlflowClient()
            for trial, run_id in self._trials.get(model, []):
                if trial == best["trial"]:
                    client.set_tag(run_id, "best", "true")
        self._guard("model", go)

    def finish(self, output_dir: Path) -> str | None:
        """Add the hashes, the dataset summary and the aggregate files, close the run, then log the resource peaks."""
        output_dir = Path(output_dir)

        def go():
            summary = json.loads((output_dir / "tuning_best.json").read_text(encoding="utf-8"))
            _log_tuning_footer(self.mlflow, output_dir, summary)
            self.mlflow.log_metrics(peak_usage())
            self.mlflow.end_run()
        self._guard("finish", go)
        if self.broken or self.run_id is None:
            return None
        if self.system_metrics:
            summarise_system_metrics(self.mlflow, self.run_id)
        return self.run_id

    def fail(self, error: BaseException) -> None:
        """The search raised: close the run as FAILED, with the error's type and message as a tag."""
        if self.broken or self.run_id is None:
            return
        with contextlib.suppress(Exception):
            self.mlflow.set_tag("error", f"{type(error).__name__}: {error}"[:250])
            self.mlflow.end_run("FAILED")


class ResourceRun:
    """A run that samples CPU and memory (MLflow system metrics) between ``start`` and ``stop``, then logs peak figures.

    For a long step whose machine size is in question, such as training: the run shows CPU and memory over time and the
    peak next to the container's memory limit, so a task that is too big or too small is visible. Use it as a ``with``
    block, or call ``start`` and ``stop`` yourself when other MLflow runs must be opened before the block ends (MLflow
    allows one active run per thread). Tracking problems are printed and ignored; ``stop`` can be called twice.
    """

    def __init__(self, tracking_uri: str, step: str, mlflow_module=None, system_metrics: bool = True,
                 experiment: str = RESOURCES_EXPERIMENT):
        self.uri, self.step, self.experiment = tracking_uri, step, experiment
        self.mlflow = mlflow_module
        self.sampled = bool(system_metrics) and system_metrics_available()
        self.run_id: str | None = None

    def start(self) -> "ResourceRun":
        try:
            check_tracking_uri(self.uri)
            self.mlflow = self.mlflow if self.mlflow is not None else require_mlflow()
            prepare_store(self.uri, self.experiment, self.mlflow)
            run = self.mlflow.start_run(run_name=self.step, log_system_metrics=self.sampled)
            self.run_id = run.info.run_id
            self.mlflow.set_tags({"run_kind": "resources", "step": self.step, "research_only": "true",
                                  "system_metrics": str(self.sampled).lower(), **_pipeline_tags()})
        except Exception as error:  # noqa: BLE001
            print(f"MLflow resource monitor is off: {type(error).__name__}: {error}", flush=True)
            self.run_id = None
        return self

    def stop(self, status: str = "FINISHED") -> None:
        run_id, self.run_id = self.run_id, None
        if run_id is None:
            return
        try:
            self.mlflow.log_metrics(peak_usage())
            self.mlflow.end_run(status)
            if self.sampled:
                summarise_system_metrics(self.mlflow, run_id)
            print(f"MLflow resource run ({self.step}): {run_id}", flush=True)
        except Exception as error:  # noqa: BLE001
            print(f"MLflow resource run not closed cleanly: {type(error).__name__}: {error}", flush=True)

    def __enter__(self) -> "ResourceRun":
        return self.start()

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.stop("FAILED" if exc_type is not None else "FINISHED")


def require_mlflow():
    try:
        import mlflow
    except ImportError as error:
        raise RuntimeError("MLflow is not installed; run `pip install -e .[tracking]`") from error
    return mlflow


def log_run(run_dir: Path, tracking_uri: str, experiment: str = SELECTION_EXPERIMENT,
            mlflow_module=None) -> str:
    """Log a finished ``train``/``demo`` directory as a selection run. Returns the parent run id.

    The parent run holds the fingerprints, the selected model and its validation
    metrics; each candidate gets a nested run with its validation metrics and,
    if ``candidate_details.json`` has one, its training-loss curve. Held-out
    test metrics are never logged here.
    """
    run_dir = Path(run_dir)
    check_tracking_uri(tracking_uri)
    if mlflow_module is None:
        mlflow_module = require_mlflow()
    metadata = json.loads((run_dir / "run_metadata.json").read_text(encoding="utf-8"))
    metrics = json.loads((run_dir / "metrics.json").read_text(encoding="utf-8"))
    details_path = run_dir / "candidate_details.json"
    details = json.loads(details_path.read_text(encoding="utf-8")) if details_path.exists() else {}
    selection = {key: value for key, value in metrics.items() if key != "held_out"}
    (run_dir / "selection_metrics.json").write_text(json.dumps(selection, indent=2) + "\n", encoding="utf-8")
    candidates = metrics.get("validation_models") or []
    selected = next((row for row in candidates if row.get("model") == metrics.get("selected_model")), {})

    prepare_store(tracking_uri, experiment, mlflow_module)
    with mlflow_module.start_run(run_name=f"train-{metadata.get('data_mode', 'run')}") as run:
        mlflow_module.set_tags({
            "data_mode": metadata["data_mode"],
            "selected_model": metrics.get("selected_model", ""),
            "run_kind": "selection",
            "research_only": "true",
        })
        mlflow_module.log_params(_flat_params(metadata))
        mlflow_module.log_metrics({"threshold": float(metrics["threshold"]),
                                   **_numeric(selected, "validation.")})
        _log_datasets_of_run(mlflow_module, metadata)
        _log_threshold_sweep(mlflow_module, run_dir / "validation_threshold_sweep.csv")
        for name in sorted(LOGGABLE_ARTIFACTS):
            if (run_dir / name).exists():
                mlflow_module.log_artifact(str(run_dir / name))
        if (run_dir / "validation_models.csv").exists():
            log_csv_table(mlflow_module, run_dir / "validation_models.csv", "tables")
        for row in candidates:
            name = row.get("model", "candidate")
            info = details.get(name, {})
            with mlflow_module.start_run(run_name=name, nested=True):
                mlflow_module.set_tags({
                    "candidate": name, "run_kind": "candidate",
                    "selected": str(name == metrics.get("selected_model")).lower(),
                    "implementation": info.get("implementation", "unknown"),
                })
                params = {"threshold": row.get("threshold")}
                params.update({f"model.{key}": value for key, value in (info.get("params") or {}).items()})
                mlflow_module.log_params({key: "" if value is None else str(value)[:500]
                                          for key, value in params.items()})
                values = _numeric(row, "validation.")
                if "fit_seconds" in info:
                    values["fit_seconds"] = float(info["fit_seconds"])
                mlflow_module.log_metrics(values)
                for step, loss in enumerate(info.get("loss_history") or []):
                    mlflow_module.log_metric("training_loss", float(loss), step=step)
        write_run_pointer(run_dir, run.info.run_id, "selection")
        return run.info.run_id


def _log_datasets_of_run(mlflow_module, metadata: dict) -> None:
    contexts = {"train": "training", "calibration": "calibration", "validation": "validation"}
    log_datasets(mlflow_module, [split_dataset_spec(
        split, contexts[split], stays=size.get("stays"), hours=size.get("hours"), data_mode=metadata["data_mode"],
        source_parquet_sha256=metadata.get("source_parquet_sha256"), splits_csv_sha256=metadata.get("splits_csv_sha256"))
        for split, size in (metadata.get("split_sizes") or {}).items() if split in contexts])


# Validation operating points of the selected model, one step per threshold (step = threshold x 1000), so the MLflow
# Charts tab draws a curve instead of single bars.
SWEEP_METRICS = {"normalized_hourly_utility": "utility", "early_detection_recall": "early_detection_recall",
                 "false_alert_events_per_nonseptic_patient_day": "false_alert_events_per_nonseptic_patient_day"}


def _log_threshold_sweep(mlflow_module, path: Path) -> int:
    if not path.is_file():
        return 0
    sweep = pd.read_csv(path)
    for row in sweep.to_dict("records"):
        # Thresholds go down to 0.001 apart, so steps count thousandths; hundredths would merge neighbours.
        step = int(round(float(row["threshold"]) * 1000))
        for column, name in SWEEP_METRICS.items():
            value = row.get(column)
            if isinstance(value, (int, float)) and math.isfinite(value):
                mlflow_module.log_metric(f"validation_sweep.{name}", float(value), step=step)
    return len(sweep)
