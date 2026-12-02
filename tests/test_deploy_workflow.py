"""Workflow 2 lets you pick the environment and region, deploys in three jobs, and uses no stored AWS keys."""

import unittest
from pathlib import Path

from workflow_helpers import load_workflow, workflow_steps

PATH = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "2-env-lifecycle.yml"


class DeployWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.text = PATH.read_text(encoding="utf-8")
        self.workflow = load_workflow("2-env-lifecycle.yml")
        self.inputs = self.workflow["on"]["workflow_dispatch"]["inputs"]
        self.jobs = self.workflow["jobs"]

    def steps(self, job):
        return {s["name"]: s for s in self.jobs[job]["steps"] if "name" in s}

    def test_environment_and_region_are_chosen_at_start(self):
        self.assertEqual(self.inputs["environment"]["options"], ["dev", "staging", "prod"])
        regions = self.inputs["region"]["options"]
        self.assertIn("ap-southeast-1", regions)
        self.assertIn("ap-southeast-2", regions)
        for job in ("deploy-plan", "deploy-stack", "deploy-serve", "tools", "status", "verify", "teardown"):
            self.assertEqual(self.jobs[job]["environment"], "${{ inputs.environment }}", job)

    def test_the_deploy_plans_from_changes_and_can_be_overridden(self):
        self.assertEqual(self.inputs["deploy_mode"]["default"], "auto")
        self.assertEqual(self.inputs["deploy_mode"]["options"], ["auto", "dry run", "stack and images only", "full deploy"])
        plan = self.steps("deploy-plan")
        self.assertEqual(plan["Plan the deploy from what changed"]["id"], "plan")
        self.assertEqual(plan["Plan the deploy from what changed"]["env"]["RETRAIN"], "no")      # training belongs to workflow 3
        self.assertEqual(self.jobs["deploy-stack"]["if"], "needs.deploy-plan.outputs.stack == 'true'")
        self.assertIn("needs.deploy-plan.outputs.serve == 'true'", self.steps("deploy-serve")["Publish the promoted model and serve it, then smoke test"]["if"])
        self.assertIn("needs.deploy-plan.outputs.verify == 'true'", self.steps("deploy-serve")["Verify every deployed component"]["if"])
        self.assertEqual(set(self.jobs["deploy-plan"]["outputs"]), {"stack", "ready", "serve", "images", "verify", "validate", "any", "stages"})

    def test_the_deploy_is_three_jobs_that_log_in_again(self):
        self.assertEqual(self.jobs["deploy-stack"]["needs"], "deploy-plan")
        self.assertEqual(self.jobs["deploy-serve"]["needs"], ["deploy-plan", "deploy-stack"])
        for job in ("deploy-plan", "deploy-stack", "deploy-serve"):
            self.assertLessEqual(self.jobs[job]["timeout-minutes"], 60, job)               # under the one hour an AWS login lasts
            uses = [str(s.get("uses", "")) for s in self.jobs[job]["steps"]]
            self.assertIn("./.github/actions/aws-environment", uses, job)

    def test_a_requested_full_deploy_is_never_skipped_quietly(self):
        check = self.steps("deploy-stack")["Check that a model is ready to deploy (full deploy only)"]
        self.assertEqual(check["if"], "inputs.deploy_mode == 'full deploy'")

    def test_the_checkout_has_history_for_the_plan(self):
        checkout = [s for s in self.jobs["deploy-plan"]["steps"] if str(s.get("uses", "")).startswith("actions/checkout")][0]
        self.assertEqual(checkout["with"]["fetch-depth"], 0)

    def test_state_is_remembered_only_after_everything_passed(self):
        self.assertEqual(self.steps("deploy-serve")["Remember what this deploy did"]["if"], "success()")

    def test_verify_is_not_run_as_a_second_failure_after_publish_fails(self):
        steps = self.steps("deploy-serve")
        self.assertEqual(steps["Publish the promoted model and serve it, then smoke test"]["id"], "serve")
        self.assertIn("steps.serve.outcome == 'success'", steps["Verify every deployed component"]["if"])

    def test_a_dry_run_changes_nothing(self):
        self.assertIn("inputs.deploy_mode != 'dry run'", self.jobs["deploy-serve"]["if"])            # the plan also turns every flag off

    def test_credentials_come_from_oidc_only(self):
        self.assertEqual(self.workflow["permissions"]["id-token"], "write")
        self.assertNotIn("secrets.AWS", self.text)
        self.assertNotIn("aws-access-key-id", self.text)
        self.assertIn("./.github/actions/aws-environment", self.text)
        environment_action = (PATH.parents[2] / ".github" / "actions" / "aws-environment" / "action.yml")
        self.assertIn("./.github/actions/aws-target", environment_action.read_text(encoding="utf-8"))
        expanded = workflow_steps("2-env-lifecycle.yml", "deploy-stack")
        credentials = next(step for step in expanded if step.get("uses", "").startswith("aws-actions/configure-aws-credentials@"))
        self.assertEqual(credentials["with"]["role-to-assume"], "${{ steps.resolve.outputs.role }}")

    def test_role_name_matches_the_bootstrap_template(self):
        template = (PATH.parents[2] / "infra" / "bootstrap" / "github-oidc.yaml").read_text(encoding="utf-8")
        for environment in ("dev", "staging", "prod"):
            self.assertIn(f"github-deploy-{environment}-${{AWS::Region}}", template)
        resolver = (PATH.parents[2] / "scripts" / "resolve_aws_target.py").read_text(encoding="utf-8")
        self.assertIn('role = f"arn:aws:iam::{account_id}:role/github-deploy-{environment}-{region}"', resolver)
        self.assertIn("./.github/actions/aws-environment", self.text)
        environment_action = (PATH.parents[2] / ".github" / "actions" / "aws-environment" / "action.yml")
        self.assertIn("./.github/actions/aws-target", environment_action.read_text(encoding="utf-8"))

    def test_explicit_role_takes_precedence_over_account_role(self):
        action = (PATH.parents[2] / ".github" / "actions" / "aws-target" / "action.yml").read_text(encoding="utf-8")
        resolver = (PATH.parents[2] / "scripts" / "resolve_aws_target.py").read_text(encoding="utf-8")
        self.assertIn("role-arn: ${{ vars.AWS_DEPLOY_ROLE_ARN }}", self.text)
        self.assertIn("account-id: ${{ vars.AWS_ACCOUNT_ID }}", self.text)
        self.assertIn("ROLE_ARN_VAR: ${{ inputs.role-arn }}", action)
        target = next(step for step in workflow_steps("2-env-lifecycle.yml", "deploy-stack")
                      if step.get("_composite_action") == "./.github/actions/aws-target"
                      and step.get("id") == "resolve")
        self.assertEqual(target["env"]["ROLE_ARN_VAR"], "${{ vars.AWS_DEPLOY_ROLE_ARN }}")
        explicit = resolver.index("if role_arn:")
        account = resolver.index("elif account_id")
        self.assertLess(explicit, account)

    def test_trust_policy_accepts_the_id_based_subject(self):
        template = (PATH.parents[2] / "infra" / "bootstrap" / "github-oidc.yaml").read_text(encoding="utf-8")
        for environment in ("dev", "staging", "prod"):
            self.assertIn(f"repo:${{GitHubRepository}}:environment:{environment}", template)
            self.assertIn(f"repo:${{OwnerName}}@${{GitHubOwnerId}}/${{RepoName}}@${{GitHubRepositoryId}}:environment:{environment}", template)
        script = (PATH.parents[2] / "scripts" / "bootstrap_github_oidc.sh").read_text(encoding="utf-8")
        self.assertIn("GitHubOwnerId=", script)
        self.assertIn("GitHubRepositoryId=", script)

    def test_workflows_with_aws_access_install_only_hash_locked_packages(self):
        import re

        for name in ("2-env-lifecycle.yml", "3-train-and-release.yml", "4-demo-and-monitor.yml"):
            workflow = PATH.parents[2] / ".github" / "workflows" / name
            lines = [
                line
                for step in workflow_steps(name)
                for line in step.get("run", "").splitlines()
            ]
            for line in lines:
                if "pip install" not in line or line.strip().startswith("#"):
                    continue
                locked = "--require-hashes" in line
                own_package = re.search(r"pip install --no-deps (-e )?\.", line)
                tooling = re.search(r"pip install (--upgrade )?(pip|uv|pip-audit)\b", line)
                self.assertTrue(locked or own_package or tooling, f"{workflow.name}: unpinned install: {line.strip()}")

    def test_mlflow_floor_matches_the_api_the_registry_uses(self):
        text = (PATH.parents[2] / "pyproject.toml").read_text(encoding="utf-8")
        # registry.py logs models with the MLflow 3 name= argument; psutil beside it is for MLflow system metrics
        self.assertRegex(text, r'tracking = \["mlflow>=3\.0,<4"(, "psutil>=[0-9.]+,<[0-9]+")?\]')

    def test_untrusted_text_goes_through_env_not_inline(self):
        for job in self.jobs.values():
            for step in job.get("steps", []):
                self.assertNotIn("${{ inputs.", step.get("run", ""))


if __name__ == "__main__":
    unittest.main()
