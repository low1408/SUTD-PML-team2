#!/usr/bin/env python3
"""Show what the training pipeline is doing, and pick the run a release step means (for the workflow job summaries).

    python scripts/aws_run_overview.py overview --stack sepsis-dev --region ap-southeast-2 [--run-id <run>]
    python scripts/aws_run_overview.py resolve  --stack sepsis-dev --region ap-southeast-2 [--run-id <run>]

* ``overview`` prints Markdown: a table of the latest pipeline runs (id, status, step, when it started), a diagram of the stages
  of one run with the finished stages, the current stage and the coming ones coloured (GitHub draws the Mermaid block in the job
  summary), and what to do next. The run is the named one, or the newest.
* ``resolve`` is the check before a release: exactly one run must be waiting for approval (or the named run must be). It prints
  the table of waiting runs, writes ``run_id=<run>`` to ``$GITHUB_OUTPUT`` and exits 0; with none, several unnamed or a wrong name
  it exits 1 before anything has been promoted, and says which id to enter.

Why: two runs once waited at the same time, and the release step could not tell which model belonged to which run.
"""

import argparse
import os
import sys
from datetime import UTC, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aws_approval import nothing_waiting, waiting_executions  # noqa: E402
from aws_pipeline_status import current_step, failures, hours, outputs  # noqa: E402

STAGES = ["Prepare data", "Tune", "Train", "Your approval", "Evaluate and publish", "Done"]
STAGE_OF_STEP = {
    "PrepareData": 0, "PreparedOk": 0, "Tune": 1, "TunedOk": 1, "TuneFailed": 1, "TuneFailedOnDemand": 1,
    "Train": 2, "TrainedOk": 2, "TrainFailed": 2, "TrainFailedOnDemand": 2, "WaitForApproval": 3,
    "EvaluateAndPublish": 4, "PublishedOk": 4, "NotifyPublished": 5,
}
NEXT = {
    3: "**It is waiting for you.** Review the model in MLflow, then run workflow **3** with `step = release`, the model version you "
       "reviewed and the run id `{run}`.",
    4: "It is evaluating the frozen test sets once and publishing the model (about 15 to 30 minutes). Do not deploy or turn the tools off.",
}
RUNNING_TEXT = "Training is running (2 to 3 hours in all). Nothing to do: run workflow **3** with `step = status` to look again."


def stage_of(step: str) -> int:
    """Which of the six stages a Step Functions state belongs to (the set-up states count as the first)."""
    return STAGE_OF_STEP.get(step, 0)


def diagram(status: str, step: str) -> str:
    """A Mermaid flowchart of the stages: finished green, current amber (red when the run failed), coming grey."""
    now = len(STAGES) - 1 if status == "SUCCEEDED" else stage_of(step)
    done = list(range(now)) if status != "SUCCEEDED" else list(range(len(STAGES)))
    letters = "ABCDEF"
    chain = " --> ".join(f"{letters[i]}[{name}]" for i, name in enumerate(STAGES))
    bad = status in ("FAILED", "TIMED_OUT", "ABORTED")
    lines = ["```mermaid", "flowchart LR", f"  {chain}",
             "  classDef done fill:#1a7f37,color:#ffffff,stroke:#1a7f37",
             "  classDef now fill:#d4a72c,color:#000000,stroke:#9a6700",
             "  classDef bad fill:#cf222e,color:#ffffff,stroke:#cf222e",
             "  classDef todo fill:#eaeef2,color:#57606a,stroke:#afb8c1"]
    if done:
        lines.append(f"  class {','.join(letters[i] for i in done)} done")
    if status != "SUCCEEDED":
        lines.append(f"  class {letters[now]} {'bad' if bad else 'now'}")
        rest = [letters[i] for i in range(now + 1, len(STAGES))]
        if rest:
            lines.append(f"  class {','.join(rest)} todo")
    lines.append("```")
    return "\n".join(lines)


def runs(stepfunctions, machine: str, limit: int = 5) -> list[dict]:
    items = stepfunctions.list_executions(stateMachineArn=machine, maxResults=limit).get("executions", [])
    return sorted(items, key=lambda item: item["startDate"], reverse=True)


def table(rows: list[tuple]) -> list[str]:
    lines = ["| Run id | Status | Step | Started (UTC) | Running for |", "|---|---|---|---|---|"]
    for name, status, step, started, age in rows:
        lines.append(f"| `{name}` | {status} | {step or '-'} | {started:%Y-%m-%d %H:%M} | {age} |")
    return lines


def overview(stepfunctions, machine: str, run_id: str | None = None, now: datetime | None = None) -> str:
    now = now or datetime.now(UTC)
    found = runs(stepfunctions, machine)
    if not found:
        return "### Training pipeline\n\nNo run exists yet. Start one with workflow **3**, `step = train`.\n"
    rows, steps = [], {}
    for item in found:
        step = current_step(stepfunctions, item["executionArn"]) if item["status"] == "RUNNING" else ""
        steps[item["name"]] = step
        rows.append((item["name"], item["status"], step, item["startDate"], hours(item["startDate"], item.get("stopDate"), now)))
    chosen = next((item for item in found if item["name"] == run_id), None) if run_id else found[0]
    out = ["### Training pipeline", ""] + table(rows)
    waiting = [w["name"] for w in waiting_executions(stepfunctions, machine)]
    if len(waiting) > 1:
        out += ["", f"> **{len(waiting)} runs are waiting for approval** ({', '.join(f'`{n}`' for n in waiting)}). "
                "Each made its own candidate model: a release step needs the run id of the one you reviewed."]
    if chosen is None:
        return "\n".join(out + ["", f"No run named `{run_id}` among the latest {len(found)}."]) + "\n"
    step = steps[chosen["name"]]
    out += ["", f"#### Run `{chosen['name']}`" + (" (the newest)" if chosen is found[0] else ""), "",
            diagram(chosen["status"], step), ""]
    if chosen["status"] == "RUNNING":
        stage = stage_of(step)
        out.append(NEXT.get(stage, RUNNING_TEXT).format(run=chosen["name"]))
    elif chosen["status"] == "SUCCEEDED":
        out.append("Finished and published. Next: workflow **2** with `action = deploy` serves the model, then workflow **4**.")
    else:
        out += [f"**This run {chosen['status'].lower().replace('_', ' ')}.**", ""]
        out += [f"- {line}" for line in failures(stepfunctions, chosen["executionArn"]) or ["no failure details were recorded"]]
    return "\n".join(out) + "\n"


def resolve(stepfunctions, machine: str, run_id: str | None = None) -> tuple[str, str]:
    """(run name, table) of the run a release means. Raises ValueError, with the table when it helps, if that is not clear."""
    waiting = waiting_executions(stepfunctions, machine)
    names = [w["name"] for w in waiting]
    started = {item["name"]: item["startDate"] for item in runs(stepfunctions, machine, limit=50)}
    listing = "\n".join(table([(w["name"], "RUNNING", "WaitForApproval", started.get(w["name"], datetime.now(UTC)),
                                hours(started.get(w["name"], datetime.now(UTC)))) for w in waiting]))
    if run_id:
        if run_id not in names:
            raise ValueError(f"run {run_id} is not waiting for approval. Waiting: {', '.join(names) or 'none'}\n{listing}")
        return run_id, listing
    if not names:
        raise ValueError(nothing_waiting(stepfunctions, machine))
    if len(names) > 1:
        raise ValueError(f"{len(names)} runs are waiting for approval; enter the run id of the one you reviewed:\n{listing}")
    return names[0], listing


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("action", choices=["overview", "resolve"])
    parser.add_argument("--stack", required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--run-id", default="")
    args = parser.parse_args(argv)
    import boto3

    session = boto3.Session(region_name=args.region)
    found = outputs(session.client("cloudformation"), args.stack)
    if not found.get("PipelineArn"):
        print("There is no training pipeline in this environment yet: run workflow 2 with `action = deploy`.")
        return 0 if args.action == "overview" else 1
    stepfunctions = session.client("stepfunctions")
    if args.action == "overview":
        print(overview(stepfunctions, found["PipelineArn"], args.run_id or None))
        return 0
    try:
        name, listing = resolve(stepfunctions, found["PipelineArn"], args.run_id or None)
    except ValueError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    print(f"Run to release: {name}\n{listing}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as handle:
            handle.write(f"run_id={name}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
