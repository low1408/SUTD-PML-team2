"""Model registry for frozen bundles (L01): register, promote, resolve.

Needs the optional ``tracking`` extra and a local SQLite store
(``sqlite:///artifacts/mlflow.db``); the registry does not work with the old
``file:`` store.

* ``register_bundle`` logs a run's ``model.joblib`` as an MLflow model,
  registers a new version of ``sepsis-warning`` and points the ``candidate``
  alias at it. The bundle's SHA-256 and the data, split and feature
  fingerprints are stored as version tags.
* ``promote`` moves an alias (``production`` by default) to a version. It
  needs the name of the person who reviewed the version, and records the
  version it replaced so a rollback is one more ``promote``.
* ``resolve_model`` turns ``models:/sepsis-warning@production`` (or
  ``models:/sepsis-warning/3``) into a local bundle path plus its expected
  SHA-256, which ``serve`` checks before loading. The selection run's
  validation summary is downloaded next to the bundle for the API's model card.

Joblib files can run code when loaded, so a bundle is only loaded after its
hash matches the one recorded when it was registered. Everything stays in the
local store; nothing here talks to a remote server.
"""

import datetime
import getpass
import json
import os
import tempfile
from pathlib import Path

import mlflow
import numpy as np
import pandas as pd
from mlflow.exceptions import MlflowException
from mlflow.models import ModelSignature
from mlflow.tracking import MlflowClient
from mlflow.types import ColSpec, Schema

from ..data import DYNAMIC, STATIC
from ..models.scoring import file_sha256, load_bundle
from .gates import require_gates
from .tracking import (
    check_tracking_uri,
    is_mlflow_app,
    is_project_server,
    package_versions,
    prepare_store,
)

MODEL_NAME = "sepsis-warning"
MODEL_EXPERIMENT = "sepsis-warning-selection"
BUNDLE_FILE = "model.joblib"
INPUT_COLUMNS = DYNAMIC + STATIC


OUTPUT_COLUMNS = (("stay_id", "string"), ("hour", "double"), ("probability", "double"), ("hourly_positive", "long"),
                  ("alert_event", "long"), ("risk_tier", "string"), ("prediction_id", "string"))
MODEL_DESCRIPTION = (
    "Early sepsis warning for adult ICU stays: a research prototype on the PhysioNet / Computing in Cardiology Challenge 2019 "
    "benchmark. Classical machine learning only (scikit-learn family). Each hour it returns a probability from {features} "
    "causal features built from that hour and earlier hours only. The target is the benchmark SepsisLabel, which turns on "
    "6 hours before the recorded sepsis onset time, so it is not a ground-truth diagnosis. Alerts apply a threshold and a "
    "cooldown chosen on the validation split. Not clinically validated; not for patient care."
)


def model_signature() -> ModelSignature:
    """The exact input and output schema of ``BundleModel.predict``, so the registry shows it instead of ``Inputs (0)``.

    Input: one row per stay and hour: ``stay_id`` and ``ICULOS`` (whole hours since ICU admission) are required, every other
    measurement may be missing. MLflow enforces the types: measurements are ``double`` columns (cast whole numbers with
    ``astype(float)``) and ``ICULOS`` is an integer column.
    """
    inputs = [ColSpec("string", "stay_id"), ColSpec("long", "ICULOS")]
    inputs += [ColSpec("double", column, required=False) for column in INPUT_COLUMNS if column != "ICULOS"]
    return ModelSignature(inputs=Schema(inputs), outputs=Schema([ColSpec(kind, name) for name, kind in OUTPUT_COLUMNS]))


def input_example() -> pd.DataFrame:
    """A made-up two-hour stay: the schema's columns, ``ICULOS`` 1 and 2, every measurement missing. No patient rows."""
    frame = pd.DataFrame({"stay_id": ["example-stay", "example-stay"], "ICULOS": [1, 2]})
    for column in INPUT_COLUMNS:
        if column != "ICULOS":
            frame[column] = np.nan
    return frame


def describe_registered_model(client, name: str, feature_count: int) -> None:
    """Give the registered model a description and scope tags once, when it has none."""
    registered = client.get_registered_model(name)
    if not registered.description:
        client.update_registered_model(name, description=MODEL_DESCRIPTION.format(features=feature_count))
    existing = registered.tags or {}
    for key, value in (("scope", "clinical research prototype; not for patient care"), ("model_family", "classical ML (scikit-learn)"),
                       ("feature_count", str(feature_count)), ("feature_causality", "current and earlier hours only"),
                       ("target", "benchmark SepsisLabel (6 h before recorded onset), not a diagnosis")):
        if key not in existing:
            client.set_registered_model_tag(name, key, value)


class BundleModel(mlflow.pyfunc.PythonModel):  # pylint: disable=abstract-method
    """MLflow wrapper around a frozen bundle, scoring the same way as the API.

    Input: hourly rows with a ``stay_id`` column plus the model inputs
    (``ICULOS`` required, other measurements may be missing). Output: one row
    per input hour with ``probability``, ``hourly_positive`` and ``alert_event``.
    """

    def load_context(self, context):
        from ..serving.service import ScoringService  # avoids a circular import at module load

        expected = context.model_config["bundle_sha256"]
        self.service = ScoringService.from_path(Path(context.artifacts["bundle"]), expected)

    def predict(self, context, model_input, params=None):
        frame = pd.DataFrame(model_input)
        if "stay_id" not in frame:
            raise ValueError("model_input needs a stay_id column")
        results = []
        for stay_id, rows in frame.groupby("stay_id", sort=False):
            records = rows.drop(columns=["stay_id"]).astype(object).where(rows.drop(columns=["stay_id"]).notna(), None)
            scored = self.service.score(str(stay_id), records.to_dict(orient="records"))
            hours = pd.DataFrame(scored["hours"])
            hours.insert(0, "stay_id", stay_id)
            results.append(hours)
        return pd.concat(results, ignore_index=True)


def _client(tracking_uri: str) -> MlflowClient:
    check_tracking_uri(tracking_uri)
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_registry_uri(tracking_uri)
    return MlflowClient(tracking_uri=tracking_uri, registry_uri=tracking_uri)


def pipeline_run_tags() -> dict:
    """The id of the pipeline run (Step Functions execution) that trained the model, when it ran in the cloud pipeline.

    It lets a reviewer match a model version in the MLflow UI with the run id the release workflow asks for.
    """
    run = os.environ.get("SEPSIS_PIPELINE_RUN", "").strip()
    return {"pipeline_run": run} if run else {}


def register_bundle(run_dir: Path, tracking_uri: str, run_id: str | None = None,
                    name: str = MODEL_NAME, alias: str = "candidate") -> str:
    """Log ``run_dir/model.joblib`` as an MLflow model and register it. Returns the version.

    ``run_id`` attaches the model to an existing selection run (from
    ``tracking.log_run``); otherwise a new run is created.
    """
    run_dir = Path(run_dir)
    bundle_path = run_dir / BUNDLE_FILE
    sha = file_sha256(bundle_path)
    bundle = load_bundle(bundle_path, sha)
    metadata = json.loads((run_dir / "run_metadata.json").read_text(encoding="utf-8"))
    prepare_store(tracking_uri, MODEL_EXPERIMENT, mlflow)
    requirements = [f"{package}=={version}" for package, version in package_versions().items() if version]

    with mlflow.start_run(run_id=run_id):
        if run_id is None:
            # No selection run to attach to: keep the validation summary with the model anyway,
            # because the promotion gates and GET /model read it.
            for artifact in SELECTION_FILES:
                if (run_dir / artifact).is_file():
                    mlflow.log_artifact(str(run_dir / artifact))
        info = mlflow.pyfunc.log_model(
            name="model", python_model=BundleModel(), artifacts={"bundle": str(bundle_path)},
            model_config={"bundle_sha256": sha}, pip_requirements=requirements,
            signature=model_signature(), input_example=input_example(),
        )
    tags = {
        "bundle_sha256": sha,
        "model_name": bundle["model_name"],
        "threshold": str(bundle["threshold"]),
        "cooldown_hours": str(bundle["cooldown"]),
        "window_hours": str(bundle["window"]),
        "synthetic": str(bool(bundle["synthetic"])).lower(),
        "data_mode": metadata.get("data_mode", ""),
        "git_commit": metadata.get("git_commit") or "",
        "feature_columns_sha256": metadata.get("feature_columns_sha256", ""),
        "splits_csv_sha256": metadata.get("splits_csv_sha256") or "",
        "research_only": "true",
        "registered_by": caller_identity(tracking_uri),
        **pipeline_run_tags(),
    }
    version = mlflow.register_model(info.model_uri, name, tags=tags)
    client = _client(tracking_uri)
    client.update_model_version(name, version.version, description=(
        f"{bundle['model_name']} bundle, threshold {bundle['threshold']}, cooldown {bundle['cooldown']} h. "
        "Research model on a benchmark label; not for patient care."
    ))
    describe_registered_model(client, name, len(bundle["feature_columns"]))
    client.set_registered_model_alias(name, alias, version.version)
    return str(version.version)


def caller_identity(tracking_uri: str) -> str:
    """Who is acting: the AWS principal on the SageMaker MLflow App or the ECS MLflow server, else the local user.

    On AWS the principal is what separates the person who registered a version from the one who approves it,
    so a task running as the training role and one running as the approver role are different identities.
    """
    if is_mlflow_app(tracking_uri) or is_project_server(tracking_uri):
        import boto3

        return boto3.client("sts").get_caller_identity()["Arn"]
    return f"local:{getpass.getuser()}"


def _principal(identity: str) -> str:
    """An assumed-role ARN without its session name, so two sessions of one role compare equal."""
    if ":assumed-role/" in identity:
        return identity.rsplit("/", 1)[0]
    return identity


def selection_summary(client, name: str, version: str) -> dict | None:
    """The validation summary logged with the version's run, or None."""
    run_id = client.get_model_version(name, str(version)).run_id
    if not run_id:
        return None
    with tempfile.TemporaryDirectory(prefix="sepsis-gates-") as temp:
        try:
            path = mlflow.artifacts.download_artifacts(run_id=run_id, artifact_path="selection_metrics.json",
                                                       dst_path=temp)
        except (mlflow.exceptions.MlflowException, OSError):
            return None
        return json.loads(Path(path).read_text(encoding="utf-8"))


def promote(tracking_uri: str, version: str, reviewed_by: str, name: str = MODEL_NAME,
            alias: str = "production", *, require_real_data: bool = False, identity: str | None = None) -> dict:
    """Point ``alias`` at ``version`` after the gates pass and a named review. Returns what changed.

    The approver is recorded from the caller's identity, not only the typed
    name. On AWS the approver must be a different principal from the one that
    registered the version (the training job's role, or another person).
    """
    if not reviewed_by or not reviewed_by.strip():
        raise ValueError("promotion needs the name of the reviewer (--reviewed-by)")
    client = _client(tracking_uri)
    target = client.get_model_version(name, str(version))
    target_version = str(target.version)
    try:
        previous = str(client.get_model_version_by_alias(name, alias).version)
    except mlflow.exceptions.MlflowException:
        previous = None
    if previous == target_version:
        raise ValueError(f"{name}@{alias} already points at version {target_version}")
    gates = require_gates(selection_summary(client, name, target_version), require_real_data=require_real_data)
    approver = identity or caller_identity(tracking_uri)
    registered_by = target.tags.get("registered_by", "")
    if approver.startswith("arn:") and _principal(approver) == _principal(registered_by):
        raise ValueError(
            f"{approver} registered version {target_version} and cannot also approve it; "
            "a different person or role must promote"
        )
    now = datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds")
    for key, value in ((f"{alias}_reviewed_by", reviewed_by.strip()), (f"{alias}_approved_by", approver),
                       (f"{alias}_promoted_at", now), (f"previous_{alias}", previous or "none"),
                       (f"{alias}_gates", json.dumps({g["gate"]: g["detail"] for g in gates})[:4900])):
        client.set_model_version_tag(name, target_version, key, value)
    client.set_registered_model_alias(name, alias, target_version)
    return {"name": name, "alias": alias, "version": target_version, "previous": previous,
            "reviewed_by": reviewed_by.strip(), "approved_by": approver, "promoted_at": now, "gates": gates}


def parse_model_uri(model_uri: str) -> tuple[str, str | None, str | None]:
    """``models:/name@alias`` or ``models:/name/version`` -> (name, alias, version)."""
    if not model_uri.startswith("models:/"):
        raise ValueError("model URI must look like models:/sepsis-warning@production or models:/sepsis-warning/3")
    path = model_uri[len("models:/"):]
    if "@" in path:
        name, alias = path.split("@", 1)
        return name, alias, None
    name, _, version = path.partition("/")
    if not version:
        raise ValueError("model URI needs an @alias or a /version")
    return name, None, version


def resolve_model(model_uri: str, tracking_uri: str, download_dir: Path | None = None) -> tuple[Path, str, dict]:
    """Download a registered bundle; return (local path, expected SHA-256, version tags).

    The caller loads the bundle with the returned hash, so a file that changed
    after registration is refused.
    """
    name, alias, version = parse_model_uri(model_uri)
    client = _client(tracking_uri)
    try:
        found = client.get_model_version_by_alias(name, alias) if alias else client.get_model_version(name, version)
    except MlflowException as error:
        ref = f"{name}@{alias}" if alias else f"{name}/{version}"
        raise ValueError(
            f"Registered model ref '{ref}' does not exist or could not be resolved in MLflow: {error}. "
            "Train and promote a model for this account first; "
            "use 'stack and images only' for a deployment with no model."
        ) from error
    expected = found.tags.get("bundle_sha256")
    if not expected:
        raise ValueError(f"{name} version {found.version} has no bundle_sha256 tag; refusing to load it")
    target = Path(download_dir or tempfile.mkdtemp(prefix="sepsis-model-"))
    local = Path(mlflow.artifacts.download_artifacts(artifact_uri=f"models:/{name}/{found.version}",
                                                     dst_path=str(target)))
    matches = list(local.rglob(BUNDLE_FILE))
    if len(matches) != 1:
        raise ValueError(f"expected one {BUNDLE_FILE} in {name} version {found.version}, found {len(matches)}")
    _download_selection_files(found.run_id, matches[0].parent)
    return matches[0], expected, {"version": str(found.version), **found.tags}


SELECTION_FILES = ("selection_metrics.json", "run_metadata.json", "manifest.json")


def _download_selection_files(run_id: str | None, target: Path) -> None:
    """Copy the selection run's validation summary next to the bundle, for the API's model card.

    Skipped quietly when the version was registered without a logged selection run.
    """
    if not run_id:
        return
    for name in SELECTION_FILES:
        try:
            mlflow.artifacts.download_artifacts(run_id=run_id, artifact_path=name, dst_path=str(target))
        except (mlflow.exceptions.MlflowException, OSError):
            continue
