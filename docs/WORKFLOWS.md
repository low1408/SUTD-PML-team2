# Workflows: four of them, and what each choice does

There are four workflows in `.github/workflows/`. Only the first starts by itself; the other three are one form each, where you pick
**one choice** (`action` or `step`) and fill only the fields whose label starts with that choice.

| # | Workflow (Actions tab) | Starts | What it is for |
|---|---|---|---|
| **1** | **1. CI · test and build images** | by itself on pull requests and pushes to main, weekly; also by hand | Lint, tests, security scans; builds the commit-tagged images when the change needs them |
| **2** | **2. Environment · deploy, tools, check, teardown** | by hand | Create or update the AWS environment, switch the tools on and off, check it, remove it |
| **3** | **3. Model · train, release, status** | by hand | Start a training run, see where it is, review and release the model, reject or stop a run, collect the results |
| **4** | **4. Demo · replay and monitor** | by hand | Send traffic through the served model, build the Evidently reference, make the drift report, run a load test |

## What you see while a run happens

Every run of 2, 3 and 4 is built to be read on the run page:

* **The run title** says what was chosen: for example `3 Model · release · dev · run 9ded0b85-… · model v2`.
* **The first job, "What this run will do"**, draws the stages of the choice as a diagram and echoes the fields it understood (for
  a release: the model version and the run id), so a wrong field is visible before anything changes.
* **Each stage is a job** with a numbered name ("3 · Promote model v2", "4 · Approve run 9ded0b85…"). GitHub draws these as a graph
  on the run page and colours them while they run; a stage that is not part of your choice is greyed out and skipped.
* **Workflow 3 starts with "1 · Where the pipeline is"**: a table of the latest training runs (id, status, step, started) and a
  diagram of the run's stages with the finished ones green and the current one amber, plus what to do next. This is the overall view.
* **The last job, "What happened"**, draws the same diagram again coloured by result, lists each stage as done, FAILED or not
  reached, and says what to do next.

Click a job to see its steps; the diagrams are in the **Summary** tab of the run.

## 2. Environment: the `action` choice

| `action` | What it does | Fields it uses |
|---|---|---|
| `status` (default) | Shows what runs, the MLflow and Evidently addresses, and what bills | none |
| `deploy` | Plans from what changed, builds the images, updates the stack, waits for MLflow and Evidently to be healthy, serves the newest approved model if there is one, smoke-tests and verifies. Three jobs: Plan, Images and stack, Serve and verify. Never starts a training run | `deploy_mode` |
| `scale-up` | Switches MLflow, Evidently and the database on. Optionally opens their pages to your address | `tools_which`, `tools_my_address` (`x.x.x.x/32`, or `everyone`) |
| `scale-to-zero` | Switches them off and closes the browser rule. Stops the billing (about $0.10 an hour while on) | `tools_which` |
| `verify` | Checks every component. A red Lambda line before the first model is served is expected | none (a served model is checked when the stack has one) |
| `drift-check` | Read-only CloudFormation drift detection on the stack and every nested stack. It fails when a resource was changed by hand and lists the resource and the properties that differ. The changes the power actions make on purpose (an ECS service's desired count, the rule that opens the tool pages to your address) are notes, not failures. A stack that does not exist ends green. It also runs by itself every Sunday for `dev`, from workflow 1, and GitHub e-mails the repository owner when that run fails | none |
| `teardown` | Empty confirm box: lists what would go. `sepsis-dev` (this environment's stack name): removes the stack and keeps data, keys and images. `sepsis-dev everything`: removes all of it. Anything else changes nothing | `teardown_confirm` |

`deploy_mode`: `auto` runs only the stages the changes need; `stack and images only` never serves; `full deploy` also serves and
fails at once, with what to do, if no approved model is published yet. `dry run` prints the plan and changes nothing. A deploy serves the newest approved model; to serve an older one, publish it with workflow 3 `release`.
With an existing stack the images are built before the stack update, so a changed service command never meets an old image.

**The live alias follows the model.** After a serve, `aws_deploy.sh serve` checks which model the Lambda `live` alias holds. SAM publishes no new Lambda version when only a parameter value changes (a new model), so the alias could keep serving the old one while the release reported success. In an environment that shifts all at once (dev) the script publishes a version and moves the alias; where a canary protects traffic (staging, prod) it stops and prints the two commands. The smoke test then asks the live API for its bundle hash and fails if it is not the one just published.

**Images are reused when nothing in them changed.** Images are tagged by commit and the registries are immutable, so a new commit used to mean three new images, even when only a workflow or a doc changed. Now every command that uses images first runs `scripts/aws_image_tag.py`: it finds the newest commit that has all the images and compares it with this commit. If none of the files that go into an image changed (`image_inputs` in `ci/change_rules.json`: the Dockerfile, `.dockerignore`, `pyproject.toml`, `requirements`, `README.md`, `src/sepsis_warning`), the deploy uses those images and builds nothing; otherwise it builds its own as before. The job log says which, in a line starting "Images:". It needs the full git history, so the AWS jobs check out with `fetch-depth: 0`; if the history or the registries cannot be read it builds. Switch it off with `REUSE_IMAGES` unset (local runs do not reuse).

## 3. Model: the `step` choice

| `step` | What it does | Fields it uses |
|---|---|---|
| `status` (default) | Shows the pipeline runs: table, diagram of the stages, what to do next | none |
| `train` | Builds the images, copies the real data once, switches MLflow on, starts a run. The job ends when the run has started; the training takes 2 to 3 hours in AWS. Spot is used for tune and train, with one on-demand attempt if a Spot step fails. `train_options` picks the data and models: `default` reuses the prepared data and trains the four standard models; `all models` also tunes and fits the three hand-written NumPy models (slower; each is searched like its scikit-learn counterpart; each candidate's `fit_seconds` is in `candidate_details.json` and in the MLflow candidate runs); `numpy models only` fits just the NumPy models and the constant-prior reference; `optuna search` (alone or `all models with optuna search`, `numpy models only with optuna search`) tunes with Optuna's TPE sampler and median pruning instead of random sampling, with the same trial budget, folds and score (see `docs/mlflow.md`); `... and prepare data again` also redoes the data step | `train_options` |
| `release` | After you reviewed the model in MLflow: **check** which run is meant, **promote** the version, **approve** the run, **wait** for the one frozen evaluation and the publish, **serve** the model | `release_model_version`, `run_id` |
| `reject` | Says no to the model a run is waiting with | `run_id` (the reason recorded is who rejected it) |
| `stop-run` | Ends a run on purpose (for example an old one that still waits) | `run_id` (required) |
| `collect-results` | Copies the aggregate results from S3 into the repository as a pull request. Once, at the very end | `collect_dry_run`, `run_id`, `release_model_version` (it always takes the newest drift metrics and never the failure-example figure) |

**Two fields look alike in `release`.** The **model version** is a short number such as `2` (the MLflow model page, the approval
e-mail). The pipeline **run id** is a long id such as `9ded0b85-79a4-…` (workflow 3, step `status`, lists them; the model's MLflow
page shows it in the tag `pipeline_run` for models trained after this change). The check job stops before anything is promoted if:

* the version is empty, or is not a whole number (it says so, and points at the run id field if that is what you typed);
* the run id is only digits (it looks like a version);
* two or more runs are waiting for approval and you did not say which (it lists them with their start times);
* the run you named is not waiting.

Promote and approve are separate jobs that run under different task roles, so the reviewer and the approver remain different
principals. The GitHub user who started the run is recorded as the reviewer and the decider.

## 4. Demo and monitor: the `step` choice

| `step` | What it does | Fields it uses |
|---|---|---|
| `all` (default) | Traffic through the API, then the Evidently reference, then a 6 minute pause for the prediction log (Firehose buffers up to 5 minutes), then the drift report | `demo_split`, `demo_stays` |
| `demo-traffic` | Many different stays through `/score`, no page. Fills the prediction log | `demo_split`, `demo_stays` |
| `demo-ward` | A ward replay page for a few stays, kept in the private bucket (never in the repository or a workflow artifact) | `demo_split` |
| `monitor-reference` | The Evidently reference of the served model, once per model. Stops at once, saying so, if the pipeline has not prepared the data yet | none |
| `monitor-report` | Compares the last days of the prediction log with the reference. Below 200 rows it publishes no drift metrics | none (1 day of log) |
| `performance` | A bounded Locust load test (up to 10 users, 120 seconds) with temporary Hospital B payloads | none (5 users, 60 seconds, 500 records) |

`demo_split = external_test` is hospital B and needs the frozen evaluation that a release has done.

**Why the forms are small.** Each form has at most seven fields. Settings that were almost never changed (demo seed and beds, the drift window, the load-test numbers) are fixed in the `env` block at the top of workflow 4; change them there in a pull request when you really need to.

## Setting it up on GitHub

Repository **Settings → Environments**: create `dev`, `staging` and `prod`. Each environment needs these **variables** (not secrets):

| Variable | Meaning |
|---|---|
| `AWS_ACCOUNT_ID` | the AWS account, so the role name `github-deploy-<environment>-<region>` is found |
| `AWS_REGION` | the default region for the environment (`ap-southeast-1` or `ap-southeast-2`) |
| `AWS_DEPLOY_ROLE_ARN` | optional: a full role ARN that takes precedence over the account id |
| `BUDGET_EMAIL`, `ALERT_EMAIL` | where the budget alert and the alarms and approval e-mail go |

Repository variable `AUTO_PREBUILD` set to `false` turns off the image prebuild in workflow 1. There are no AWS secrets: login is
OpenID Connect, with the roles that `scripts/bootstrap_github_oidc.sh` creates.

**The approval gate.** Every AWS job names its environment, so GitHub applies the environment's protection rules to it. For `staging`
and `prod` add **Required reviewers** (Settings → Environments → the environment): a run then waits on the run page with a
*Review deployments* button until a reviewer approves it, before any AWS call. Untick *Prevent self-review* if you are the only
reviewer. Limit *Deployment branches* to `main`. Required reviewers are free for public repositories and need a paid plan for private
ones. The environment is called `prod`, not `production`, because the AWS roles trust the environment names `dev`, `staging` and
`prod`. The model approval itself (promote, then approve the run) is a separate control inside the release step.

## Where the old workflows went

The 13 earlier workflow files are in `.github/workflows-archive/` (GitHub does not run them).

| Earlier workflow | Now |
|---|---|
| tests, images (prebuild) | **1** |
| deploy | **2** `deploy` (training is no longer part of it) |
| power, verify | **2** `scale-up`, `scale-to-zero`, `status`, `verify` |
| teardown | **2** `teardown` |
| pipeline (start, status, stop) | **3** `train`, `status`, `stop-run` |
| model-release (promote, answer approval) | **3** `release`, `reject` |
| collect-results | **3** `collect-results` |
| demo, monitor | **4** `demo-*`, `monitor-*`, `all` |
| performance | **4** `performance` |
| release 1, 2, 3 (the three buttons) | **3** `train`, **3** `release`, **4** `all` |

Shared steps live in `.github/actions/`: `aws-environment` (login and locked tools), `build-images`, `serve-model` (publish, serve,
smoke test). The logic is in `scripts/aws_*`, which the workflows call, so a workflow is a thin sequence of jobs.
