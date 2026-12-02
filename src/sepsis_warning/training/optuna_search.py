"""The Optuna search of ``tune --search optuna`` for one model: TPE sampling and median pruning on the same folds and score.

The rule, so it is declared in one place:

* **Score.** Mean average precision over the patient-grouped folds of the training split, the same as the random search.
* **Budget.** The reference settings (always scored first, in full, never pruned) and then up to ``trials`` further distinct
  configurations. A configuration Optuna proposes twice is not fitted twice: its earlier score is returned to the sampler
  and no new trial is recorded. The search stops after ``5 * trials`` proposals even if the space is smaller than the budget.
* **Sampler.** ``TPESampler`` seeded from the run seed and the model's position, so a rerun proposes the same sequence.
* **Pruner.** ``MedianPruner``: after each fold the trial reports its running mean average precision, and it is stopped
  when that is below the median of the earlier trials at the same fold. The first ``STARTUP_TRIALS`` trials (the reference
  counts) are never pruned. A pruned trial is kept in the results with the folds it finished and ``pruned`` set; it is never
  the winner.
* **Space.** The lists of ``tuning_space.toml``, as categorical choices.

Optuna is imported only here, so the default search needs nothing extra (``pip install -e ".[tuning]"``).
"""

import json
import math
import time

STARTUP_TRIALS = 3
PROPOSALS_PER_TRIAL = 5
NAN = float("nan")


def search_model(name: str, entry: dict, space: dict, *, trials: int, table, columns: list[str], folds: list, seed: int,
                 model_index: int, on_trial=None, progress=print, stays: int = 0, hours: int = 0) -> list[dict]:
    """Search one model; returns its result rows (``tuning.RESULT_COLUMNS``), the reference first."""
    try:
        import optuna
    except ImportError as error:
        raise ValueError('--search optuna needs the optuna package: pip install -e ".[tuning]"') from error
    from . import tuning

    optuna.logging.set_verbosity(optuna.logging.WARNING)
    reference = dict(entry.get("params", {}))
    rows: list[dict] = []
    scored: dict[str, float] = {}          # configuration -> its mean AP, so a repeated proposal is not fitted again

    def record(params: dict, stats: dict, pruned: bool) -> dict:
        row = {"model": name, "trial": len(rows), "is_reference": not rows, "params": json.dumps(params, sort_keys=True),
               **stats, "pruned": pruned}
        rows.append(row)
        if on_trial is not None:
            on_trial(row)
        shown = f"AP {stats['cv_ap_mean']:.4f}" + ("" if pruned else f" +/- {stats['cv_ap_std']:.4f} AUROC {stats['cv_auroc_mean']:.4f}")
        progress(f"  {name} #{row['trial']:<2} {shown} ({stats['fit_seconds']}s, {stats['folds_scored']} folds)"
                 f"{'  [reference]' if row['is_reference'] else ''}{'  [pruned]' if pruned else ''}")
        return row

    progress(f"Tuning {name} with Optuna (TPE sampler, median pruner): the reference and up to {trials} more configurations "
             f"x {len(folds)} folds on {stays} stays ({hours} hours)")
    study = optuna.create_study(
        direction="maximize", sampler=optuna.samplers.TPESampler(seed=seed * 1000 + model_index),
        pruner=optuna.pruners.MedianPruner(n_startup_trials=STARTUP_TRIALS, n_warmup_steps=0))

    # The reference settings first, in full. When every searched value is one of the choices it also teaches the study.
    running: dict[int, float] = {}
    reference_stats = tuning.cross_validate(entry["kind"], reference, table, columns, folds, seed,
                                            after_fold=lambda step, mean: running.__setitem__(step - 1, mean))
    record(reference, {**reference_stats}, False)
    scored[json.dumps(reference, sort_keys=True)] = reference_stats["cv_ap_mean"]
    distributions = {key: optuna.distributions.CategoricalDistribution(tuple(values)) for key, values in space.items()}
    if all(reference.get(key) in values for key, values in space.items()):
        study.add_trial(optuna.trial.create_trial(
            params={key: reference[key] for key in space}, distributions=distributions,
            value=reference_stats["cv_ap_mean"], intermediate_values=dict(running)))

    def objective(trial) -> float:
        params = {**reference, **{key: trial.suggest_categorical(key, list(values)) for key, values in sorted(space.items())}}
        key = json.dumps(params, sort_keys=True)
        if key in scored:
            return scored[key]
        progress_so_far = {"folds": 0, "mean": NAN}
        started = time.perf_counter()

        def after_fold(step: int, mean: float) -> None:
            progress_so_far.update(folds=step, mean=mean)
            trial.report(mean, step - 1)
            if trial.should_prune():
                raise optuna.TrialPruned()

        try:
            stats = tuning.cross_validate(entry["kind"], params, table, columns, folds, seed, after_fold=after_fold)
        except optuna.TrialPruned:
            scored[key] = progress_so_far["mean"]
            record(params, {"cv_ap_mean": progress_so_far["mean"], "cv_ap_std": NAN, "cv_auroc_mean": NAN, "cv_auroc_std": NAN,
                            "folds_scored": progress_so_far["folds"], "fit_seconds": round(time.perf_counter() - started, 2)}, True)
            raise
        scored[key] = stats["cv_ap_mean"]
        record(params, stats, False)
        return stats["cv_ap_mean"]

    proposals = 0
    while len(rows) < trials + 1 and proposals < PROPOSALS_PER_TRIAL * max(trials, 1):
        proposals += 1
        study.optimize(objective, n_trials=1, catch=())
    if any(not math.isfinite(row["cv_ap_mean"]) and not row["pruned"] for row in rows):
        raise ValueError(f"{name}: a configuration produced no score")
    return rows
