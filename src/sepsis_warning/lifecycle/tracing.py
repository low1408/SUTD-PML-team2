"""MLflow tracing for the scoring API and the command line. Off unless ``MLFLOW_TRACKING_URI`` is set.

    export MLFLOW_TRACKING_URI=http://<mlflow host>:5000      # where the traces go (the project's tracking-URI rule applies)
    export SEPSIS_MLFLOW_HOSTS=<public host>                  # only for a team server on a public address
    export MLFLOW_EXPERIMENT_NAME=my-experiment               # optional; this is the default

``setup_tracing`` points MLflow at that server and experiment. ``traced`` wraps a function in a span, and ``command_span`` wraps a
whole command. Both do nothing when tracing is off or mlflow is not installed (the Lambda image has no mlflow), so the scoring
service never depends on a tracking server being up: a tracing problem is printed once and never raised into a request.

There is no framework to autolog: the model is scikit-learn, whose ``mlflow.sklearn.autolog`` records training runs, not traces, and
the pipeline already logs those itself. So the spans are explicit. Inputs and outputs are captured in full, which for the scoring
API includes the hourly vital signs of a stay: only point this at a server the team has agreed may hold that data.
"""

import contextlib
import functools
import os

EXPERIMENT = "my-experiment"
_ENABLED = False


def setup_tracing(experiment: str | None = None) -> bool:
    """Turn tracing on when ``MLFLOW_TRACKING_URI`` is set. Returns whether it is on; never raises."""
    global _ENABLED  # pylint: disable=global-statement
    uri = os.environ.get("MLFLOW_TRACKING_URI", "").strip()
    if not uri:
        return False
    try:
        import mlflow

        from .tracking import check_tracking_uri

        check_tracking_uri(uri)   # the project's rule: local stores, its own ECS server or MLflow App; others need approval
        mlflow.set_tracking_uri(uri)
        mlflow.set_experiment(experiment or os.environ.get("MLFLOW_EXPERIMENT_NAME") or EXPERIMENT)
    except Exception as error:  # noqa: BLE001  a tracking problem must not stop scoring or a command
        print(f"MLflow tracing is off: {type(error).__name__}: {error}", flush=True)
        _ENABLED = False
        return False
    _ENABLED = True
    return True


def enabled() -> bool:
    return _ENABLED


def traced(name: str, span_type: str = "CHAIN"):
    """Decorator: record each call as a span with its arguments and result. A no-op while tracing is off."""
    def decorate(function):
        wrapped = []

        @functools.wraps(function)
        def call(*args, **kwargs):
            if not _ENABLED:
                return function(*args, **kwargs)
            if not wrapped:
                import mlflow

                wrapped.append(mlflow.trace(name=name, span_type=span_type)(function))
            return wrapped[0](*args, **kwargs)
        return call
    return decorate


@contextlib.contextmanager
def command_span(name: str, inputs: dict | None = None):
    """Context manager: one span around a whole command, flushed before the process exits. A no-op while tracing is off."""
    if not _ENABLED:
        yield
        return
    import mlflow

    try:
        with mlflow.start_span(name=name, span_type="CHAIN") as span:
            span.set_inputs(inputs or {})
            yield
    finally:
        mlflow.flush_trace_async_logging()
