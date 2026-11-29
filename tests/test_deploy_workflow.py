"""The deploy workflow lets you pick the environment and region, and uses no stored AWS keys."""

import unittest
from pathlib import Path

from workflow_helpers import load_workflow, workflow_steps

PATH = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "deploy.yml"


class DeployWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.text = PATH.read_text(encoding="utf-8")
        self.workflow = load_workflow("deploy.yml")
        self.inputs = self.workflow["on"]["workflow_dispatch"]["inputs"]

    def test_environment_and_region_are_chosen_at_start(self):
        self.assertEqual(self.inputs["environment"]["options"], ["dev", "staging", "prod"])
        regions = self.inputs["region"]["options"]
        self.assertIn("ap-southeast-1", regions)
        self.assertIn("ap-southeast-2", regions)
        self.assertEqual(self.workflow["jobs"]["deploy"]["environment"], "${{ inputs.environment }}")

    def test_the_deploy_plans_from_changes_and_can_be_overridden(self):
        self.assertEqual(self.inputs["mode"]["default"], "auto")
        self.assertEqual(self.inputs["mode"]["options"], ["auto", "stack and images only", "full deploy"])
        self.assertEqual(self.inputs["retrain"]["options"], ["auto", "yes", "no"])
        self.assertIs(self.inputs["dry_run"]["default"], False)
        self.assertIs(self.inputs["force_prepare"]["default"], False)
        steps = {s["name"]: s for s in self.workflow["jobs"]["deploy"]["steps"] if "name" in s}
        self.assertEqual(steps["Plan the deploy from what changed"]["id"], "plan")
        for name, flag in (("Stack and images", "stack"), ("Wait for the hosted tools to be running and healthy", "ready"),
                           ("Start a real-data training run", "retrain"), ("Publish the promoted model and serve it", "serve"),
                           ("Smoke test the deployed API", "serve")):
            self.assertIn(f"steps.plan.outputs.{flag} == 'true'", steps[name]["if"], name)

    def test_a_requested_full_deploy_is_never_skipped_quietly(self):
        steps = {s["name"]: s for s in self.workflow["jobs"]["deploy"]["steps"] if "name" in s}
        check = steps["Check that a model is ready to deploy (full deploy only)"]
        self.assertIn("inputs.mode == 'full deploy'", check["if"])
        self.assertIn("!inputs.dry_run", check["if"])

    def test_the_checkout_has_history_for_the_plan(self):
        checkout = [s for s in self.workflow["jobs"]["deploy"]["steps"] if str(s.get("uses", "")).startswith("actions/checkout")][0]
        self.assertEqual(checkout["with"]["fetch-depth"], 0)

    def test_state_is_remembered_only_after_everything_passed(self):
        steps = {s["name"]: s for s in self.workflow["jobs"]["deploy"]["steps"] if "name" in s}
        self.assertTrue(steps["Remember what this deploy did"]["if"].startswith("success()"))

    def test_verify_is_not_run_as_a_second_failure_after_publish_fails(self):
        steps = {step["name"]: step for step in self.workflow["jobs"]["deploy"]["steps"] if "name" in step}
        publish = steps["Publish the promoted model and serve it"]
        verify = steps["Verify every deployed component"]
        self.assertEqual(publish["id"], "publish")
        self.assertIn("steps.publish.outcome == 'success'", verify["if"])

    def test_credentials_come_from_oidc_only(self):
        self.assertEqual(self.workflow["permissions"]["id-token"], "write")
        self.assertNotIn("secrets.AWS", self.text)
        self.assertNotIn("aws-access-key-id", self.text)
        self.assertIn("./.github/actions/aws-environment", self.text)
        environment_action = (PATH.parents[2] / ".github" / "actions" / "aws-environment" / "action.yml")
        self.assertIn("./.github/actions/aws-target", environment_action.read_text(encoding="utf-8"))
        expanded = workflow_steps("deploy.yml", "deploy")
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
        target = next(step for step in workflow_steps("deploy.yml", "deploy")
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

        for name in ("deploy.yml", "pipeline.yml", "power.yml", "teardown.yml", "model-release.yml"):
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
        self.assertIn('tracking = ["mlflow>=3.0,<4"]', text)    # registry.py logs models with the MLflow 3 name= argument

    def test_untrusted_text_goes_through_env_not_inline(self):
        for step in self.workflow["jobs"]["deploy"]["steps"]:
            self.assertNotIn("inputs.model_uri", step.get("run", ""))


if __name__ == "__main__":
    unittest.main()
