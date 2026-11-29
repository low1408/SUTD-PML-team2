# Run order: what to click, in which order

Everything is started from **GitHub → Actions → the workflow → Run workflow**, or happens by itself (workflow 1). Waiting is most of the
time: a first real run takes about 3.5 hours, nearly all of it the training in AWS. For what every choice does see
[WORKFLOWS.md](WORKFLOWS.md).

## The sequence

| # | Workflow and choice | What to fill | What it does | You are done when |
|---|---|---|---|---|
| 0 | once per AWS account | `scripts/bootstrap_github_oidc.sh`, then the GitHub environments (see below) | Creates the keyless login and the deploy roles | the GitHub environment has `AWS_ACCOUNT_ID`, `AWS_REGION` |
| 1 | **2** · `action = deploy` | `deploy_mode = auto` | Creates the environment: images, stack, MLflow and Evidently healthy (15 to 25 min) | the three deploy jobs are green |
| 2 | **3** · `step = train` | nothing | Copies the real data once and starts a training run, then ends | the job is green; the run continues in AWS (2 to 3 h) |
| 3 | **3** · `step = status` | nothing | Shows the runs and which one waits | the diagram's "Your approval" stage is amber and the table says `WaitForApproval` |
| 4 | review | MLflow page (`scale-up` shows its address) | Check metrics, that the data was real, and note the **model version** and the **run id** | you are satisfied |
| 5 | **3** · `step = release` | `release_model_version` (a number such as `2`), `run_id` (the long id, needed when several runs wait) | Check → promote → approve → wait for the publish → serve | all six stage jobs are green |
| 6 | **4** · `step = all` | nothing | Traffic through the API, Evidently reference, 6 minute pause, drift report | the Evidently page shows the project |
| 7 | **3** · `step = collect-results` | `collect_dry_run` first, then unticked | Opens a pull request with the aggregate results | the pull request exists; review the figures |
| 8 | **2** · `action = scale-to-zero` | nothing | Stops the tools: only storage bills | the summary says the tools are off |
| 9 | **2** · `action = teardown` | an empty `teardown_confirm` first (lists what would go), then `sepsis-dev everything` | Removes the environment when the project is over | the summary says it was removed |

Look at any time with **3** · `step = status` (training and approvals) and **2** · `action = status` (what runs and what it costs). Neither
waits in the queue behind a running change.

## Setting up the GitHub side (once)

1. From an admin shell for the AWS account: `AWS_REGION=<region> GITHUB_REPO=<owner/name> bash scripts/bootstrap_github_oidc.sh`.
   It creates the login (no stored keys) and the deploy roles, and sets `AWS_ACCOUNT_ID`, `AWS_REGION` and `AWS_DEPLOY_ROLE_ARN`.
2. In each GitHub environment (`dev`, `staging`, `prod`) set `BUDGET_EMAIL` and `ALERT_EMAIL`. For `staging` and `prod` add required
   reviewers: that is the gate in front of every AWS job. Details: [WORKFLOWS.md](WORKFLOWS.md#setting-it-up-on-github).
3. Check `infra/params/<environment>.json`: all three run on ECS with Spot for the long steps.

## Things that trip people up

- **A green training job only means the run started.** The run itself takes hours; read workflow 3 · `status`.
- **Model version and run id are different fields.** The version is a short number (`2`). The run id is the long id (`9ded0b85-…`).
  The release check names both and refuses a mix-up before it changes anything.
- **Two runs waiting at once** (an old run was never answered): the release check stops and lists them. Name the one you reviewed in
  `run_id`. End an old one with workflow 3 · `stop-run` and its run id (the plain stop used to end only the newest).
- **Do not run `deploy` or `scale-to-zero` while a training step is running.** A stack update restarts MLflow, which the run needs.
- **Use `deploy_mode = dry run` first** if you are unsure: it prints the plan and changes nothing.
- **MLflow or Evidently address stopped loading:** it changed when a service restarted. `action = status` prints the new one;
  `scale-up` with `tools_my_address` (your address as `x.x.x.x/32`) reopens browser access.
- **If a Spot step is taken back by AWS,** that step runs once more on on-demand Fargate; a second failure ends the run with the failure e-mail.

## Cost in one table

| What | Costs while | How to keep it low |
|---|---|---|
| Training task (4 vCPU, 16 GB) | the run (about 2 h) | tune and train use Fargate Spot (up to 70% off); prepare and the final evaluation are short and on demand |
| MLflow, Evidently UI, database | they are on, about $0.10 an hour together | **2** · `scale-to-zero` when you are not using them: the biggest saving |
| Lambda scoring | per request | nothing to do |
| Storage, keys, images, logs | always, a few dollars a month | `teardown` removes the stack when the project is over |

More detail: [ecs-runbook.md](ecs-runbook.md) (components, costs, failure scenarios), [cicd.md](cicd.md) (what runs automatically),
[deploy-to-any-account.md](deploy-to-any-account.md) (the one-time setup).
