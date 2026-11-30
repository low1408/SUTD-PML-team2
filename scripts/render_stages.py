#!/usr/bin/env python3
"""Draw the stages of a workflow run as a diagram for the job summary, before the run and after it.

    python scripts/render_stages.py model release                       # at the start: every stage is still to do
    python scripts/render_stages.py model release --result check=success --result promote=failure ...   # at the end

``flow`` is env, model or ops (workflows 2, 3 and 4) and ``step`` the choice made in the form. Each stage is one job of the run,
so the diagram matches the graph GitHub draws on the run page. Colours: finished green, failed red, skipped or not reached grey,
cancelled amber. A stage that the job results do not mention yet is shown as to do.
"""

import argparse
import sys

FLOWS: dict[tuple[str, str], list[tuple[str, str]]] = {
    ("env", "deploy"): [("plan", "1 Plan"), ("stack", "2 Images and stack"), ("serve", "3 Serve and verify")],
    ("env", "scale-up"): [("tools", "Start MLflow, Evidently and the database")],
    ("env", "scale-to-zero"): [("tools", "Stop the tools")],
    ("env", "status"): [("status", "Show what is running and what it costs")],
    ("env", "verify"): [("verify", "Check every component")],
    ("env", "drift-check"): [("drift", "Find resources changed by hand")],
    ("env", "teardown"): [("teardown", "Remove the environment")],
    ("model", "status"): [("situation", "Show the pipeline runs")],
    ("model", "train"): [("situation", "1 Show the runs"), ("train", "2 Copy data and start training")],
    ("model", "release"): [("situation", "1 Show the runs"), ("check", "2 Check which run"), ("promote", "3 Promote the model"),
                           ("approve", "4 Approve the run"), ("publish", "5 Evaluate and publish"), ("serve", "6 Serve the model")],
    ("model", "reject"): [("situation", "1 Show the runs"), ("check", "2 Check which run"), ("reject", "3 Reject the run")],
    ("model", "stop-run"): [("situation", "1 Show the runs"), ("stop", "2 Stop the run")],
    ("model", "collect-results"): [("situation", "1 Show the runs"), ("collect", "2 Collect results and open a pull request")],
    ("ops", "all"): [("demo", "1 Traffic through the API"), ("reference", "2 Evidently reference"),
                     ("settle", "3 Wait for the prediction log"), ("report", "4 Drift report")],
    ("ops", "demo-traffic"): [("demo", "Traffic through the API")],
    ("ops", "demo-ward"): [("demo", "Ward replay page")],
    ("ops", "monitor-reference"): [("reference", "Evidently reference")],
    ("ops", "monitor-report"): [("report", "Drift report")],
    ("ops", "performance"): [("performance", "Bounded load test")],
}
STYLE = {
    "success": ("done", "fill:#1a7f37,color:#ffffff,stroke:#1a7f37"),
    "failure": ("bad", "fill:#cf222e,color:#ffffff,stroke:#cf222e"),
    "cancelled": ("stopped", "fill:#d4a72c,color:#000000,stroke:#9a6700"),
    "skipped": ("skipped", "fill:#eaeef2,color:#57606a,stroke:#afb8c1,stroke-dasharray:4"),
    "todo": ("todo", "fill:#ffffff,color:#24292f,stroke:#8c959f"),
}


def stages(flow: str, step: str) -> list[tuple[str, str]]:
    try:
        return FLOWS[(flow, step)]
    except KeyError:
        raise ValueError(f"unknown flow/step {flow} {step}; known: {sorted(FLOWS)}") from None


def render(flow: str, step: str, results: dict[str, str] | None = None) -> str:
    results = results or {}
    found = stages(flow, step)
    letters = [chr(ord("A") + i) for i in range(len(found))]
    chain = " --> ".join(f'{letter}["{label}"]' for letter, (_, label) in zip(letters, found, strict=True))
    lines = ["```mermaid", "flowchart LR", f"  {chain}"]
    for name, style in STYLE.values():
        lines.append(f"  classDef {name} {style}")
    for letter, (job, _) in zip(letters, found, strict=True):
        state = results.get(job, "todo")
        lines.append(f"  class {letter} {STYLE.get(state, STYLE['todo'])[0]}")
    lines.append("```")
    return "\n".join(lines)


def table(flow: str, step: str, results: dict[str, str]) -> str:
    icon = {"success": "done", "failure": "FAILED", "cancelled": "cancelled", "skipped": "skipped"}
    rows = ["| Stage | Result |", "|---|---|"]
    rows += [f"| {label} | {icon.get(results.get(job, ''), 'not reached')} |" for job, label in stages(flow, step)]
    return "\n".join(rows)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("flow", choices=["env", "model", "ops"])
    parser.add_argument("step")
    parser.add_argument("--result", action="append", default=[], metavar="JOB=RESULT")
    parser.add_argument("--table", action="store_true", help="also print the table of results")
    parser.add_argument("--title", default="")
    args = parser.parse_args(argv)
    results = dict(item.split("=", 1) for item in args.result)
    try:
        out = [render(args.flow, args.step, results)]
    except ValueError as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1
    if args.table:
        out.append(table(args.flow, args.step, results))
    print((f"### {args.title}\n\n" if args.title else "") + "\n\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
