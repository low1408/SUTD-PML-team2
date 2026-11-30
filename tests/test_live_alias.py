"""The live alias must serve the model that was just published (fake aws; no AWS account is touched)."""

import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
NEW, OLD = "c08ec6522f21" + "0" * 52, "e9a379215aa5" + "0" * 52
ARN = "arn:aws:lambda:ap-southeast-2:123456789012:function:sepsis-dev-scoring:live"

FAKE_AWS = r'''#!/usr/bin/env bash
echo "aws $*" >> "$CALLS"
case "$1 $2" in
  "cloudformation describe-stacks")
    if printf '%s' "$*" | grep -q "LiveAliasArn"; then echo "$ALIAS_ARN"; exit 0; fi
    if printf '%s' "$*" | grep -q "DeploymentType"; then echo "$DEPLOYMENT"; exit 0; fi
    exit 0 ;;
  "lambda get-function-configuration")
    if printf '%s' "$*" | grep -q ":live"; then
      if [ -f "$MOVED" ]; then echo "$LATEST_SHA"; else echo "$LIVE_SHA"; fi
    else echo "$LATEST_SHA"; fi
    exit 0 ;;
  "lambda publish-version") echo 4; exit 0 ;;
  "lambda update-alias") [ "$KEEP_OLD" = 1 ] || touch "$MOVED"; exit 0 ;;
esac
exit 0
'''
FAKE_PYTHON = r'''#!/usr/bin/env bash
case "$1" in
  *call_scoring_url.py) echo "{\"bundle_sha256\": \"$HEALTH_SHA\"}"; exit 0 ;;
esac
exec "$REAL_PYTHON" "$@"
'''


def run(command, *, live=OLD, latest=NEW, deployment="AllAtOnce", serving_mode="lambda", alias_arn=ARN, keep_old="0", health=NEW,
        published=NEW):
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        for name, body in (("aws", FAKE_AWS), ("fake_python", FAKE_PYTHON)):
            path = temp / name
            path.write_text(body)
            path.chmod(path.stat().st_mode | stat.S_IEXEC)
        (temp / "state").mkdir()
        (temp / "state" / "model_sha256").write_text(published + "\n")
        calls = temp / "calls.log"
        env = {**os.environ, "PATH": f"{temp}:{os.environ['PATH']}", "AWS_REGION": "ap-southeast-2", "ENVIRONMENT": "dev",
               "CALLS": str(calls), "STATE": str(temp / "state"), "ALIAS_ARN": alias_arn, "DEPLOYMENT": deployment,
               "LIVE_SHA": live, "LATEST_SHA": latest, "MOVED": str(temp / "moved"), "KEEP_OLD": keep_old,
               "SERVING_MODE": serving_mode, "PYTHON": str(temp / "fake_python"), "REAL_PYTHON": sys.executable,
               "HEALTH_SHA": health}
        result = subprocess.run(["bash", str(ROOT / "scripts" / "aws_deploy.sh"), command], env=env, capture_output=True,
                                text=True, cwd=ROOT, check=False)
        return result, calls.read_text() if calls.exists() else ""


class EnsureLiveTests(unittest.TestCase):
    def test_a_live_alias_that_already_serves_the_model_is_left_alone(self):
        result, calls = run("ensure-live", live=NEW)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("serves model c08ec6522f21", result.stdout)
        self.assertNotIn("publish-version", calls)
        self.assertNotIn("update-alias", calls)

    def test_a_stale_alias_is_moved_to_a_new_version_when_the_environment_shifts_all_at_once(self):
        result, calls = run("ensure-live")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SAM published no new version", result.stdout)
        self.assertIn("aws lambda publish-version --function-name sepsis-dev-scoring", calls)
        self.assertIn("aws lambda update-alias --function-name sepsis-dev-scoring --name live --function-version 4", calls)
        self.assertIn("now points at version 4", result.stdout)

    def test_the_function_name_comes_from_the_stack_output_not_a_guess(self):
        result, calls = run("ensure-live", alias_arn=ARN.replace("sepsis-dev-scoring", "other-scoring"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--function-name other-scoring --name live", calls)

    def test_a_canary_environment_is_not_moved_by_hand_and_says_what_to_run(self):
        for deployment in ("Canary10Percent5Minutes", "Canary10Percent10Minutes", "Linear10PercentEvery1Minute"):
            result, calls = run("ensure-live", deployment=deployment)
            self.assertNotEqual(result.returncode, 0, deployment)
            self.assertIn(deployment, result.stderr)
            self.assertIn("aws lambda publish-version", result.stderr)
            self.assertNotIn("update-alias", calls)

    def test_a_function_that_did_not_get_the_model_fails_before_anything_is_moved(self):
        result, calls = run("ensure-live", latest=OLD)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("did not put model c08ec6522f21", result.stderr)
        self.assertNotIn("update-alias", calls)

    def test_an_alias_that_will_not_move_fails_the_release(self):
        result, _ = run("ensure-live", keep_old="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("serves model e9a379215aa5, not c08ec6522f21", result.stderr)

    def test_a_stack_without_the_alias_output_fails_instead_of_passing_unchecked(self):
        result, calls = run("ensure-live", alias_arn="")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no LiveAliasArn output", result.stderr)
        self.assertNotIn("update-alias", calls)

    def test_the_root_stack_exposes_the_alias_for_the_script(self):
        root = (ROOT / "infra" / "cloudformation" / "root.yaml").read_text(encoding="utf-8")
        outputs = root[root.index("\nOutputs:"):]
        block = outputs[outputs.index("  LiveAliasArn:"):].split("\n  ApiBaseUrl:")[0]
        self.assertIn("Condition: UseLambda", block)
        self.assertIn("!GetAtt Serverless.Outputs.LiveAliasArn", block)

    def test_fargate_serving_has_no_alias_to_check(self):
        result, calls = run("ensure-live", serving_mode="fargate")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("get-function-configuration", calls)

    def test_serve_runs_the_check_after_the_stack_update(self):
        script = (ROOT / "scripts" / "aws_deploy.sh").read_text(encoding="utf-8")
        body = script[script.index("cmd_serve() {"):script.index("ensure_live_serves_model() {")]
        self.assertLess(body.index("cmd_stack DeployScoringService=true"), body.index("ensure_live_serves_model"))


class CheckServedTests(unittest.TestCase):
    def test_the_published_bundle_answering_passes(self):
        result, _ = run("check-served", health=NEW)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("serves the published bundle c08ec6522f21", result.stdout)

    def test_a_short_bundle_prefix_that_matches_passes(self):
        result, _ = run("check-served", health=NEW[:12])
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_the_old_model_answering_fails_the_release(self):
        result, _ = run("check-served", health=OLD)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("serves bundle e9a379215aa5, not the published c08ec6522f21", result.stderr)

    def test_a_health_answer_without_a_bundle_fails(self):
        result, _ = run("check-served", health="")
        self.assertNotEqual(result.returncode, 0)

    def test_the_serve_action_checks_the_served_bundle_before_the_predict_call(self):
        action = yaml.safe_load((ROOT / ".github" / "actions" / "serve-model" / "action.yml").read_text(encoding="utf-8"))
        smoke = next(step for step in action["runs"]["steps"] if step["name"].startswith("Smoke test"))["run"]
        self.assertLess(smoke.index("check-served"), smoke.index("POST /predict"))


if __name__ == "__main__":
    unittest.main()
