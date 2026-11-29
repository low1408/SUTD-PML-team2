# Workflows: what each option does

Eleven workflows, one page. The display-name prefixes group them by lifecycle. **Automatic** ones start by themselves; every other workflow is started by hand
(**Actions → the workflow → Run workflow**), and the automatic ones also have a Run workflow button. For the click order see
[RUN-ORDER.md](RUN-ORDER.md); for what CI runs see [cicd.md](cicd.md).

Every AWS manual workflow takes **environment** (`dev`, `staging`, `prod`; staging and prod wait for their reviewers) and
**region** (`environment default`, `ap-southeast-1`, `ap-southeast-2`). The `tests` workflow has only its `run_everything`
switch. Its automatic image prebuild always targets dev and runs only on qualifying pushes to main.
AWS workflows serialize by environment, so two operations in the same environment do not overlap even when they select
different regions.

## 1. The workflows at a glance

| Group | Workflow | Starts | Needs AWS | Changes AWS? | Use it to |
|---|---|---|---|---|---|
| **1 CI** | **tests** | pull request, push to main, weekly; also by hand | no (image prebuild uses AWS on main) | no (image prebuild writes images only) | Lint, test, scan; prebuild images when needed |
| **2 Env** | **deploy** | by hand | yes | **yes** | Create or update the stack, serve a model, start training |
| **2 Env** | **power** | by hand | yes | verifies, starts or stops services | Check the deployment, see costs, start or stop billable tools |
| **2 Env** | **drift** | weekly (Sundays); also by hand | yes (read-only) | no | Find resources changed by hand: CloudFormation drift detection on the stack and its nested stacks |
| **2 Env** | **teardown** | by hand | yes | **deletes** | Plan or perform a removal |
| **3 Model** | **pipeline** | by hand | yes | starts, stops a training run | Train on real data; check or stop a run |
| **3 Model** | **model-release** | by hand | yes | model alias and pipeline decision | Promote a version, then approve or reject the waiting run |
| **3 Model** | **collect-results** | by hand, once, at the very end | yes | no (opens a pull request) | Pull the aggregate results from S3 into the repo for the report |
| **4 Ops** | **demo** | by hand | yes | writes a page to S3 | Replay stays through the live API |
| **4 Ops** | **monitor** | by hand | yes | writes reports to S3 | Build the Evidently reference, make the drift report |
| **4 Ops** | **performance** | by hand | yes | API requests and logs | Bounded Locust load against the deployed API using temporary Hospital B payloads |

### drift

Read-only. Runs CloudFormation drift detection on the root stack and every nested stack and fails when a resource was changed by
hand (the log lists the resource and the properties that differ). The two changes the **power** workflow makes on purpose, an ECS
service's desired count and the rule that opens the tool UIs to your address, are shown as notes and do not fail it. It needs
`cloudformation:DetectStackDrift`, `DescribeStackDriftDetectionStatus`, `DescribeStackResourceDrifts` and `ListStackResources`; the
default deploy role (an administrator) has them, a scoped role needs them added. GitHub emails the repository owner about a failed
scheduled run. A stack that does not exist yet ends green with a message.

## 2. deploy: option → what happens

| `mode` | `retrain` | `dry_run` | Result |
|---|---|---|---|
| `auto` | `auto` | off | The plan compares this commit with what each stage last did and runs only what is needed: **stack** (images, stack update, wait until MLflow and Evidently are healthy), **retrain** (start a real-data run), **serve** (publish the approved model, update Lambda, smoke test). Then verify and the state record |
| `auto` | `no` | off | Same, but **never** starts training. Safe default after a model exists |
| `auto` | `yes` | off | Same, plus a new training run (skipped if one is already running or the stack does not exist) |
| any | any | **on** | Prints the plan table in the run summary and executes nothing |
| `stack and images only` | n/a | off | Images and stack only. No serving, no training. The first click on a new account |
| `full deploy` | `auto` | off | Stack, then serve the newest approved model. **Fails in seconds** if no approved model is published. Trains only if no model exists |

| Other input | Effect |
|---|---|
| `force_prepare` | With a retrain: prepare the data again even though the stored data has the same settings (after changing the preparation code) |
| `model_version` | With serve: serve this published version. Empty = the newest approved one |
| `model_uri` | SageMaker MLflow App only; ignored when MLflow runs on ECS |

Output: the **Deploy plan** table (stage, yes/no, why) and a **Next** list in the run summary; on failure a diagnosis of stack events and
stopped tasks. A run that finishes green records its state in S3.

## 3. pipeline: option → what happens

| `action` | Result |
|---|---|
| `start` | Builds the images for this commit (reused if they exist), copies the data (PhysioNet only, once), starts the run, **and ends**. The run continues in AWS for hours and emails you at the approval step. The green tick only means "started" |
| `status` | Prints the latest run: its step, age, failure reason, and the Fargate tasks running now (what bills) |
| `stop` | Stops the running run; Step Functions also stops the Fargate task it started |

| Option (with `start`) | Effect |
|---|---|
| `data_source = physionet` | The real data (40,336 stays), copied once from the open-data bucket; the real-data gates apply |
| `data_source = synthetic` | A small generated fixture, a rehearsal. A model from it cannot be promoted with `require_real_data` |
| `data_source = physionet-web` | The real data downloaded over HTTPS instead (slower) |
| `prepare` ticked / unticked | Build the data first / reuse what is in S3. The build skips itself when the stored data has the same source, limit and seed |
| `limit` | PhysioNet only: stays per hospital to use, `0` = all |
| `trials` | Tuning trials per model, `0` = keep the default settings |
| `instance_type` | SageMaker only; ignored on ECS |

## 4. Reviewing and serving

| Workflow | Option | Effect |
|---|---|---|
| **model-release** | `operation = promote` | Enter `model_version` (digits only); records the reviewer and moves `@production`. Refuses an unregistered version or one registered by the same principal |
| | `require_real_data` ticked | Promotion refuses a version trained on the synthetic fixture |
| | `operation = answer approval`, `decision = approve` | Releases the waiting run: the frozen evaluation, then publishes to `models/vN/` with `registry.json` |
| | `decision = reject` | Ends the run and stores the reason |
| | `execution` | Approval only. Run id from the email; empty means the only run waiting |
| **demo** | `mode = ward` (default) | The replay page: a few stays in beds, scored hour by hour through the live API, written to the private bucket `reports/demo/<time>/`. **At most 24 beds** (a limit in `ward.py` for a readable page) and always the same seeded mix. Each stay is one request, so one prediction-log row |
| | `mode = traffic` | Sends many different stays through `/score` and makes **no page**: only the service's own prediction log grows. Use it to give **monitor** the 200 or more requests it needs |
| | `split = validation` | Hospital A validation stays. Safe before the freeze |
| | `split = internal_test` or `external_test` | Hospital A test or hospital B. **Refused** unless the served model has a recorded frozen evaluation |
| | `beds` | ward only: how many stays are on the ward (1 to 24) |
| | `stays` | traffic only: how many different stays to send (default 300) |
| | `seed` | Which random stays. Another number picks others; the same number repeats the same ones |

## 5. Tools, monitoring, checking

| Workflow | Option | Effect |
|---|---|---|
| **power** | `action = verify` | Checks every deployed component; `expect_model` also requires the scoring function and signed `/health` response |
| | `action = status` | Lists what is on, the browser URLs and estimated hourly cost |
| | `action = start` | Starts the chosen tools; MLflow also starts its database |
| | `component` | `all`, `mlflow`, `evidently` or `database` |
| | `allow_cidr` | Start only: your address as `x.x.x.x/32` opens the tool pages to it. Empty keeps them closed |
| | `allow_anywhere` | Needed to allow `0.0.0.0/0`. The tools have no login: short demos only |
| | `action = stop` | Closes browser access, stops the services and the database. Only storage is left |
| | `force` | Stop only: also while a pipeline step runs (otherwise refused) |
| **monitor** | `action = reference` | Once per model: builds the Evidently reference (hospital A validation) for the serving bundle |
| | `action = report` | Compares the last `days` of the prediction log with the reference. Writes `report.html` and `metrics.json` to `reports/monitoring/<time>/`, updates the Evidently UI, publishes CloudWatch metrics. Below 200 rows it publishes no drift metrics |
| **performance** | `sample_limit` | Downloads this many public records per hospital; up to 50 anonymized Hospital B stays are used for requests |
| | `users`, `spawn_rate`, `duration` | Locust load; capped at 10 users, 2 new users/s and 120 seconds. Requests are signed with the workflow's OIDC role |
| | result artifact | Aggregate request statistics and model provenance only. Temporary source data and payloads are not uploaded |
Output of `power` with action `verify`: a PASS, WARN or FAIL line per component in the run summary; it fails on any FAIL.

## 6. collect-results

Run it **once, after everything else is finished** (training, approval, deploy, demo, monitoring). It reads the private bucket,
copies only aggregate files into the repository and opens a pull request to `main`. Nothing on AWS changes.

| Option | Effect |
|---|---|
| `execution` | The pipeline run id. Empty = the latest run that `SUCCEEDED` |
| `model_version` | The version whose approval record is taken. Empty = the newest published |
| `include_monitoring` ticked | Also takes the newest drift report's `metrics.json` (run **monitor** first) |
| `include_failure_examples` | Also takes `fig_failure_examples.png`, which shows individual stays. Off by default |
| `dry_run` | Lists what would be collected and stops: no branch, no pull request |

| Collected into | What |
|---|---|
| `reports/results/` | The report's tables and figures, `run/` (selection files), `tuning/`, `registry.json` (who approved, the frozen evaluation time), `monitoring/metrics.json`, and `PROVENANCE.md` (run, model, commit, SHA-256 of every file, what was skipped) |
| `reports/results_test/` | `evaluation_metrics.json`, the one frozen test evaluation (aggregates only) |

Never copied: the model, the prepared data, per-patient files (`held_out_predictions.csv`, `split_manifest.csv`), ward replays, the Evidently
`report.html`. The bucket name and the AWS account id are replaced by placeholders in text files. The workflow refuses to commit anything
outside the two folders or any file that looks like patient data or a model.

One-time setting: Settings → Actions → General → **Allow GitHub Actions to create and approve pull requests**. A pull request opened by a
workflow does not start the tests: close and reopen it once. The report generator's test curves and confidence intervals need per-stay
predictions that the pipeline does not keep, so they are not part of this collection.

## 7. teardown

| `scope` | Result |
|---|---|
| `plan only` | Lists what would be removed. Nothing changes |
| `stack only` | Deletes the CloudFormation stack. Models, data, keys, images and logs are kept |
| `everything` | Also deletes both S3 buckets with every version, the image repositories, the table and the log groups; the KMS key is scheduled for deletion in 7 days |

Anything but `plan only` needs `confirm` set to the stack name (`sepsis-dev`, `sepsis-staging` or `sepsis-prod`). `everything` cannot be undone.

## 8. The automatic ones

| Workflow | Trigger | Effect |
|---|---|---|
| **tests** | pull request, push to main | Classifies the change and runs only the needed jobs. `ci-ok` is the one required check |
| | weekly | Known-vulnerability scan of the four lock files |
| | by hand, `run_everything` ticked | Runs every job; unticked compares with main |
| | qualifying push to main | Prebuilds and pushes commit-tagged images to dev ECR when CI classifies the change as needing a Docker build. Skips if no stack exists; set `AUTO_PREBUILD=false` to turn it off |
