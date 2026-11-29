# CI and CD: what runs, and when

Two rules:

* **Checks and image prebuilds run by themselves**, and only what the change needs (workflow 1).
* **Everything that changes AWS is started by hand** (workflows 2, 3 and 4). The deploy chooses its stages from what changed.
  Model approval stays a human step.

## Start here

| I want to… | Start with… | Changes AWS? |
|---|---|---|
| Check a change or understand a failed PR | **1** runs automatically; `ci-ok` is the required check | No |
| Create or update an environment, or serve a model | **2** · `action = deploy`; use `deploy_dry_run` first if unsure | Yes |
| Start a training run, or see where one is | **3** · `step = train` or `status`; a green start does not mean training finished | Yes (train) |
| Review and release a trained model | **3** · `step = release` | Yes |
| Switch the tools on or off, check a deployment | **2** · `scale-up`, `scale-to-zero`, `status`, `verify` | verify and status: no |
| Remove an environment | **2** · `teardown`; start with `plan only` | Yes; destructive options need confirmation |
| Run a demo, monitor drift, or measure API performance | **4** | Yes |
| Collect aggregate experiment results | **3** · `collect-results`; use `collect_dry_run` first | Opens a pull request |
| See the full first-time AWS sequence | [AWS run order](RUN-ORDER.md) | — |
| Look up every choice and field | [Workflow reference](WORKFLOWS.md) | — |

Every manual workflow is started from **Actions → workflow → Run workflow**. Staging and production AWS runs wait for their GitHub
environment reviewers. Thirteen earlier workflows were merged into these four; they are kept in `.github/workflows-archive/`.

## Workflow organization

There are four workflow files, directly in `.github/workflows/` because GitHub does not load workflow files from subfolders:
`1-ci-build`, `2-env-lifecycle`, `3-train-and-release` and `4-demo-and-monitor`. Each manual one is a single form with a `what to
do` choice, and each choice is a few jobs, so the run page draws a graph of the stages. The first job of every run draws the
stages of the choice, and the last job draws what happened. `scripts/render_stages.py` draws both from one list of stages; a test
checks that every choice in a form has a diagram and every diagram stage is a job.

### Where to make a change

| Concern | Source of truth | Update it when… |
|---|---|---|
| Workflow entry points, triggers, permissions, and job order | `.github/workflows/<n>-<name>.yml` | Adding or changing an Actions operation |
| Shared AWS credentials and locked Python setup | `.github/actions/aws-environment/action.yml`, `.github/actions/aws-target/action.yml`, `.github/actions/python-tools/action.yml`, `scripts/resolve_aws_target.py` | Changing environment/region/role setup or Python dependencies |
| Shared image build and model serving | `.github/actions/build-images/action.yml`, `.github/actions/serve-model/action.yml` | Changing how images are built or a model is published and served |
| Run overview and release check, stage diagrams | `scripts/aws_run_overview.py`, `scripts/render_stages.py` | Changing what the run page shows or how the release finds its run |
| Which checks and deploy stages a file change needs | `ci/change_rules.json` | Changing change classification or its CI/deploy impact |
| Rule evaluation and deploy planning | `scripts/ci_changes.py`, `scripts/deploy_plan.py` | Changing classification or plan behavior |
| Workflow contracts, change classification, and deploy-plan behavior | `tests/test_cicd.py`, `tests/test_workflows.py`, `tests/test_deploy_workflow.py`, `tests/test_ci_changes.py`, `tests/test_deploy_plan.py` | Changing triggers, shared setup, file impacts, or deploy planning |
| Newcomer instructions and workflow inputs | This guide, [workflow reference](WORKFLOWS.md), and [run order](RUN-ORDER.md) | Changing what a person selects or what a run does |

Keep GitHub workflow files flat; GitHub only discovers workflow files in
`.github/workflows/`. Put repeated *steps* in a local composite action and the logic in `scripts/`; a workflow is a thin sequence of
jobs. Keep a new operation as a new choice of the right form, not a new workflow, so the Actions list stays short. The `ci/change_rules.json` file is the
single mapping used by both CI and the deploy planner: update its categories
and test both sides whenever a file's impact changes.

For a workflow/action or rule change, run the focused contract tests and the
same workflow syntax check used in CI:

```bash
python -m unittest discover -s tests -p 'test_*ci*.py' -v
python -m unittest discover -s tests -p 'test_deploy_plan.py' -v
docker run --rm -v "$PWD:/repo" -w /repo \
  rhysd/actionlint:1.7.7@sha256:887a259a5a534f3c4f36cb02dca341673c6089431057242cdc931e9f133147e9 -color
```

`.github/CODEOWNERS` requests owner review for workflows, actions, CI rules,
infrastructure, AWS scripts, and dependency locks. To make that review
mandatory, enable **Require review from Code Owners** for `main`.

## Automatic

| When | Workflow | Does | AWS access |
|---|---|---|---|
| Pull request, push to main | **1** | Classifies the change, then runs only the jobs it needs (table below). `ci-ok` is the one required check. | none |
| Weekly | **1** | Known-vulnerability scan of the four lock files | none |
| Push to main classified as needing Docker | **1** (job prebuild-images) | Builds commit-tagged images for dev and pushes them to ECR, so deploy can reuse them | writes images only |
| Weekly | **dependabot** | Pull requests that move the pinned GitHub Actions forward | none |

### What workflow 1 runs

`scripts/ci_changes.py` sorts every changed file into a category with `ci/change_rules.json` (first matching pattern wins), and each
category names its CI jobs and deploy stages. A file nobody listed counts as `other` and runs the unit tests.

| You changed | CI jobs | A deploy would run |
|---|---|---|
| docs, README, reports | only the patient-data guard | nothing |
| tests, notebooks | unit | nothing |
| `.github/` | workflow lint (actionlint) | nothing |
| serving code (API, scoring, alerts, model loading) | unit, docker | serve |
| training code (`src/`, tuning, prepare, models) | unit, docker | retrain |
| features, schema, policy | unit, docker | retrain and serve |
| MLflow or Evidently code | unit, docker | stack |
| `infra/`, `scripts/aws_*` | unit, template checks | stack |
| `Dockerfile` | unit, docker | stack and serve |
| `requirements/`, `pyproject.toml` | unit, docker, vulnerability scan | stack and serve |

`ci-ok` passes when every job that was needed passed. A job that was not needed is skipped, which is fine. Make `ci-ok` the
required status check in the branch protection rule. Manual run: tick `run_everything` to run all jobs, or untick it to compare
with main.

## Manual: deploy (workflow 2, `action = deploy`)

| Field | Default | Meaning |
|---|---|---|
| `environment`, `region` | dev | where |
| `deploy_mode` | `auto` | `auto` runs only the stages the changes need. `stack and images only` and `full deploy` force a fixed set |
| `deploy_dry_run` | off | print the plan and run nothing |
| `deploy_model_version` | empty | which published model to serve (empty = newest approved) |

The deploy never starts a training run: that is workflow 3, step `train`.

### How the plan is made

After each successful deploy the workflow writes `deployments/<env>/state.json` to the artifact bucket: the commit each stage last
ran for (`stack`, `retrain`, `serve`) and the model version last served. The next deploy compares this commit with each stage's
commit, files changed since then go through the same rules as CI, and the facts of the account adjust the result:

* **Serve** needs an approved, published model. It is also due when a newer model than the served one exists.
* Nothing but the stack can run before the stack exists.
* `deploy_mode` overrides all of that. A full deploy that was asked for fails at once, with what to do, when no model is published.

The plan is printed in the run summary with the reason for each stage. A run that finds nothing to do says so and ends.

### Stages, in order (three jobs, each with its own AWS login)

1. **Deploy 1 · Plan**: what changed, which stages run (the dry run stops here)
2. **Deploy 2 · Images and stack**: validate (template check and change-set preview, nothing created), the model check for a full deploy,
   the images (built first when the stack already exists), the stack update, then wait for MLflow and Evidently to be healthy
3. **Deploy 3 · Serve and verify**: publish the approved model, update the Lambda, smoke test, verify every component, and write the
   state file only when everything passed

### The usual flow on a new account

| Click | What happens |
|---|---|
| **2** `deploy` | Nothing exists: creates the stack and images. No model is served yet |
| **3** `train` | Copies the data and starts the real-data run, which ends at the approval |
| (you) | review in MLflow, then **3** `release` (promotes, approves, publishes and serves) |
| **4** `all` | Traffic, reference, drift report |
| later | **2** `deploy` again: only what changed. Docs do nothing; serving code serves again |

## What stays manual, and why

* **Release** keeps promote and approve as separate jobs that run under different task roles. The step that starts training cannot
  approve its own model.
* Workflows 2, 3 and 4 act on running resources, use data, or cost money, so they remain manual.

## Good to know

* Any stack update moves the MLflow and Evidently services to the new commit's image. It is a rolling replace and takes a minute or two.
* The CI image-prebuild job skips quietly when there is no stack, and can be turned off with the repository variable `AUTO_PREBUILD` = `false`.
* Pull requests from forks never get AWS access: CI runs without any secrets.
* AWS workflows serialize by environment, including runs targeting different regions. This prevents a region alias such as
  `environment default` from bypassing the deployment lock. A `status` call is the exception: it never waits behind a running change.
* A step with a pipe into `tee` declares `shell: bash` so a failure before the pipe fails the step (a test checks it).
