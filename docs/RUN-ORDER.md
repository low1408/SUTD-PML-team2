# Run order: what to click, in which order

Everything is started from **GitHub → Actions → the workflow → Run workflow**. Waiting is most of the time (about 3.5 hours for a
first real run). The one rule: **deploy → pipeline → model-release (promote) → model-release (answer approval) → deploy → demo → monitor → performance → collect-results → teardown**.

## The short way: three buttons

The ten steps below are also available as three **5 Release** workflows. Each only calls the workflows in the table, in order, so
behaviour is the same; the cuts fall where a person has to act or where the AWS login (one hour) would run out.

| Button | Runs, in order | Takes | Then you |
|---|---|---|---|
| **5 Release · 1 build and train** | deploy (images, stack, start the real-data run) | about 30 min | wait 2 to 3 hours for the approval e-mail, review the run in MLflow |
| **5 Release · 2 approve and serve** (`model_version`) | model-release promote → answer approval → wait for the evaluation and publish → deploy (serve, smoke test, verify) | about 1 hour | |
| **5 Release · 3 demo and monitor** | demo traffic → monitor reference → 6 minute pause → monitor report | about 25 min | open the Evidently UI; **power** `stop` when done |

Each button ends with a summary that says what to do next. Not in a button, on purpose: **collect-results** (once, at the very end),
**performance**, **power** and **teardown** (they delete or cost money). A rejected model is a manual **model-release** run with
`decision = reject`. The pause in button 3 is there because the prediction log reaches S3 through Firehose, which buffers up to 5 minutes.

## 0. Once per AWS account and region (not in GitHub)

1. From an admin shell for that account: `AWS_REGION=<region> GITHUB_REPO=<owner/name> bash scripts/bootstrap_github_oidc.sh`.
   It creates the GitHub login (no stored keys) and the deploy roles, and sets `AWS_ACCOUNT_ID`, `AWS_REGION` and `AWS_DEPLOY_ROLE_ARN`.
2. In the GitHub environment (`dev`, `staging`, `prod`) set `BUDGET_EMAIL` and `ALERT_EMAIL`. For `staging` and `prod` add required
   reviewers: that is the approval gate.
3. Check `infra/params/<environment>.json`. All three files now run on ECS (no SageMaker quota) with Spot for the long steps.

## 1. The sequence

| # | Workflow | Inputs | What it does | Done when |
|---|---|---|---|---|
| 1 | **deploy** | `mode = auto` | Creates the infrastructure and the images (15 to 25 min) | Verify is green, or only the Lambda line is red on a first run |
| 2 | **pipeline** | `action = start`, `data_source = physionet`, `prepare` ticked, `trials = 6` | Copies the real data once, tunes, trains, writes the report | **pipeline** `status` says `WaitForApproval` (2 to 3 h) |
| 3 | review | MLflow UI, `reports/<run>/` in S3 | Check metrics, real-data tag and the report | You are satisfied |
| 4 | **model-release** | `operation = promote`, `model_version = 1` (digits only) | Records the reviewer and moves `@production` | It succeeds |
| 5 | **model-release** | `operation = answer approval`, `decision = approve` | Runs the one frozen evaluation and publishes the model | **pipeline** `status` says `SUCCEEDED` |
| 6 | **deploy** | `mode = auto`, `retrain = no` | Serves the model, smoke test, verify, records the state | Green |
| 7 | **demo**, then **monitor** | `mode = ward`, `split = validation`; then `mode = traffic`, `stays = 300`; then **monitor** `reference`, then `report` | The ward page shows alerts; the traffic run gives the 200 or more requests the drift report needs | The Evidently UI shows the project |
| 8 | **performance** | `sample_limit = 500`, `users = 5`, `spawn_rate = 1`, `duration = 60` | Bounded signed Locust requests using temporary Hospital B payloads | Aggregate report artifact is committed |
| 9 | **collect-results** | `dry_run` first, then unticked | Pulls aggregate model and monitoring results from S3 and opens a pull request | The pull request exists; review the figures |
| 10 | **teardown** | `scope = plan only`, then `everything` with `confirm = sepsis-dev` | Removes the environment and its retained AWS resources after results are secured | The teardown workflow confirms removal |

Between steps: **pipeline** `action = status` shows the step and what is running. **power** `action = status` prints the browser
URLs; they change every time a service restarts.

## 2. Things that trip people up

- **A green pipeline workflow only means the run started.** The run itself takes hours; read **pipeline** `status`.
- **Promote before answering approval.** The model-release operation `answer approval` releases the pipeline, and its next step refuses a model that was not promoted.
- **`model_version` is a plain number** (`1`, not `v1`). It is shown in the approval email and in the MLflow UI.
- **Do not run deploy or power stop while the pipeline is in Prepare, Tune, Train or EvaluateAndPublish.** A stack update restarts
  MLflow, which the run still needs.
- **Use `dry_run` on deploy first** if you are unsure: it prints the plan and runs nothing.
- **`retrain = no`** on the second deploy guarantees no new multi-hour training starts.
- **MLflow or Evidently URL stopped loading:** the address changed. **power** `status` shows the new one; **power** `start` with
  `allow_cidr` (your address as `x.x.x.x/32`) reopens browser access.

## 3. Cost in one table

| What | Costs while | How to keep it low |
|---|---|---|
| Training task (4 vCPU, 16 GB) | the run (about 2 h) | **Tune and Train already run on Fargate Spot** (`EcsUseSpot=true`), AWS advertises up to 70% off. Prepare and the final evaluation are short and stay on demand |
| MLflow, Evidently UI, database | they are on, about $0.10 an hour together | **power** `stop` when you are not using them: this is the biggest saving |
| Lambda scoring | per request | nothing to do |
| Storage, keys, images, logs | always, a few dollars a month | `teardown` removes the stack when the project is over |

A Spot step that AWS reclaims has no automatic retry: start **pipeline** again with `prepare` unticked (the prepared data is reused).
Set `EcsUseSpot` to `false` in the parameter file for on-demand only.

More detail: `docs/ecs-runbook.md` (components, costs, failure scenarios), `docs/cicd.md` (what runs automatically),
`docs/deploy-to-any-account.md` (the one-time setup).
