"""Reusing images: a commit that changes nothing that goes into an image uses the newest existing images."""

import datetime as dt
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import aws_image_tag as tag  # noqa: E402
import ci_changes  # noqa: E402

RULES = ci_changes.load_rules()
OLD, NEW, HEAD = "a" * 40, "b" * 40, "c" * 40


def pushed(**kinds):
    return {kind: dict(found) for kind, found in kinds.items()}


ALL = ("lambda", "training", "tools")


def images(*commits_at):
    """{kind: {commit: time}} with every kind present for each (commit, time)."""
    return {kind: dict(commits_at) for kind in ALL}


class TouchesImagesTests(unittest.TestCase):
    def test_what_the_dockerfile_copies_is_an_image_input(self):
        for path in ("Dockerfile", ".dockerignore", "pyproject.toml", "requirements/lambda.txt", "README.md",
                     "src/sepsis_warning/serving/app.py"):
            self.assertEqual(tag.touches_images([path], RULES), [path], path)

    def test_workflows_docs_tests_templates_and_scripts_are_not(self):
        for path in (".github/workflows/2-env-lifecycle.yml", ".github/actions/serve-model/action.yml", "docs/WORKFLOWS.md",
                     "tests/test_cicd.py", "infra/cloudformation/root.yaml", "scripts/aws_deploy.sh", "ci/change_rules.json",
                     "src/other_package/x.py"):
            self.assertEqual(tag.touches_images([path], RULES), [], path)

    def test_every_path_the_dockerfile_copies_is_listed(self):
        text = (ROOT / "Dockerfile").read_text()
        copied = {part for line in text.splitlines() if line.startswith("COPY ")
                  for part in line.split()[1:-1] if not part.startswith("--")}
        for source in copied:
            probe = source.rstrip("/") + ("/x" if source.endswith("/") or "." not in Path(source).name else "")
            self.assertTrue(tag.touches_images([probe], RULES), f"{source} is copied into an image but is not an image input")


class ChooseTests(unittest.TestCase):
    def test_nothing_in_an_image_changed_so_the_newest_images_are_reused(self):
        chosen, why = tag.choose(HEAD, images((OLD, "2026-01-01"), (NEW, "2026-02-01")), RULES,
                                 files_between=lambda base, head: [".github/workflows/2-env-lifecycle.yml", "docs/x.md"])
        self.assertEqual(chosen, NEW)
        self.assertIn("none of them in an image", why)

    def test_a_changed_image_input_means_a_new_build_for_this_commit(self):
        chosen, why = tag.choose(HEAD, images((NEW, "2026-02-01")), RULES,
                                 files_between=lambda base, head: ["src/sepsis_warning/serving/app.py", "docs/x.md"])
        self.assertEqual(chosen, HEAD)
        self.assertIn("src/sepsis_warning/serving/app.py", why)

    def test_a_commit_that_has_its_images_keeps_its_own_tag(self):
        chosen, _ = tag.choose(HEAD, images((HEAD, "2026-03-01"), (NEW, "2026-02-01")), RULES,
                               files_between=lambda b, h: self.fail("no comparison needed"))
        self.assertEqual(chosen, HEAD)

    def test_a_short_tag_matches_the_full_commit(self):
        chosen, _ = tag.choose(HEAD, images((HEAD[:7], "2026-03-01")), RULES, files_between=lambda b, h: [])
        self.assertEqual(chosen, HEAD)

    def test_a_commit_with_only_some_of_the_images_is_never_chosen(self):
        partial = {"lambda": {NEW: "2026-03-01"}, "training": {NEW: "2026-03-01"}, "tools": {OLD: "2026-01-01"}}
        chosen, _ = tag.choose(HEAD, partial, RULES, files_between=lambda b, h: [])
        self.assertEqual(chosen, HEAD)   # no commit has all three

    def test_when_the_newest_cannot_be_compared_an_older_one_is_tried(self):
        def files(base, head):
            return None if base == NEW else ["docs/x.md"]
        chosen, _ = tag.choose(HEAD, images((OLD, "2026-01-01"), (NEW, "2026-02-01")), RULES, files_between=files)
        self.assertEqual(chosen, OLD)

    def test_when_nothing_can_be_compared_it_builds(self):
        chosen, why = tag.choose(HEAD, images((NEW, "2026-02-01")), RULES, files_between=lambda b, h: None)
        self.assertEqual(chosen, HEAD)
        self.assertIn("cannot compare", why)

    def test_a_registry_with_no_images_builds(self):
        chosen, why = tag.choose(HEAD, {kind: {} for kind in ALL}, RULES)
        self.assertEqual(chosen, HEAD)
        self.assertIn("no commit has all the images", why)

    def test_an_older_commit_is_reused_after_a_revert_of_an_image_change(self):
        chosen, _ = tag.choose(HEAD, images((OLD, "2026-01-01"), (NEW, "2026-02-01")), RULES,
                               files_between=lambda base, head: ["Dockerfile"] if base == NEW else [])
        self.assertEqual(chosen, OLD)

    def test_the_scoring_image_is_required_when_asked(self):
        found = images((NEW, "2026-02-01"))
        found["scoring"] = {}
        self.assertEqual(tag.choose(HEAD, found, RULES, files_between=lambda b, h: [])[0], HEAD)


class FakeEcr:
    def __init__(self, tags):
        self.tags = tags

    def get_paginator(self, name):
        owner = self
        class Pages:
            def paginate(self, repositoryName):  # pylint: disable=invalid-name
                yield {"imageDetails": [{"imageTags": [t], "imagePushedAt": at} for t, at in owner.tags[repositoryName]]
                       + [{"imagePushedAt": dt.datetime(2020, 1, 1)}]}   # an untagged image is ignored
        return Pages()


class FakeCfn:
    def __init__(self, outputs):
        self.outputs = outputs

    def describe_stacks(self, StackName):  # pylint: disable=invalid-name
        if self.outputs is None:
            raise RuntimeError("does not exist")
        return {"Stacks": [{"Outputs": [{"OutputKey": k, "OutputValue": v} for k, v in self.outputs.items()]}]}


class FakeSession:
    def __init__(self, outputs, tags):
        self.clients = {"cloudformation": FakeCfn(outputs), "ecr": FakeEcr(tags)}

    def client(self, name):
        return self.clients[name]


class ResolveTests(unittest.TestCase):
    outputs = {"LambdaRepositoryUri": "1.dkr.ecr.r.amazonaws.com/lam", "TrainingRepositoryUri": "1.dkr.ecr.r.amazonaws.com/tra",
               "ToolsRepositoryUri": "1.dkr.ecr.r.amazonaws.com/too"}

    def tags(self, commit):
        at = dt.datetime(2026, 2, 1)
        return {"lam": [(f"lambda-{commit}", at)], "tra": [(f"training-{commit}", at)], "too": [(f"tools-{commit}", at), ("other", at)]}

    def test_reads_the_registries_of_the_stack_and_reuses_the_newest_images(self):
        session = FakeSession(self.outputs, self.tags(NEW))
        chosen, _ = tag.resolve("s", "r", HEAD, False, RULES, session=session, files_between=lambda b, h: ["docs/x.md"])
        self.assertEqual(chosen, NEW)

    def test_no_stack_means_build(self):
        chosen, why = tag.resolve("s", "r", HEAD, False, RULES, session=FakeSession(None, {}))
        self.assertEqual((chosen, "no stack" in why), (HEAD, True))

    def test_a_missing_registry_output_means_build(self):
        chosen, why = tag.resolve("s", "r", HEAD, False, RULES, session=FakeSession({"LambdaRepositoryUri": "x/y"}, {"y": []}))
        self.assertEqual(chosen, HEAD)
        self.assertIn("TrainingRepositoryUri", why)

    def test_scoring_mode_also_needs_the_scoring_registry(self):
        chosen, why = tag.resolve("s", "r", HEAD, True, RULES, session=FakeSession(self.outputs, self.tags(NEW)))
        self.assertEqual(chosen, HEAD)
        self.assertIn("EcrRepositoryUri", why)


class ScriptTests(unittest.TestCase):
    """aws_deploy.sh asks the resolver only when REUSE_IMAGES=yes, and never fails because of it."""

    def run_script(self, command, env_extra, resolver_output="reused123", resolver_exit=0):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            bin_dir = tmp / "bin"
            bin_dir.mkdir()
            fake = tmp / "fake_python.sh"
            fake.write_text(f'#!/usr/bin/env bash\necho "py $*" >> "{tmp}/calls"\n'
                            f'case "$1" in *aws_image_tag.py) echo "{resolver_output}"; exit {resolver_exit} ;; esac\nexit 0\n')
            fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
            (bin_dir / "aws").write_text(f'#!/usr/bin/env bash\necho "aws $*" >> "{tmp}/calls"\n'
                                         'case "$1 $2" in "cloudformation describe-stacks") echo "x/y"; exit 0;; esac\nexit 0\n')
            (bin_dir / "aws").chmod(0o755)
            env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "AWS_REGION": "ap-southeast-2", "ENVIRONMENT": "dev",
                   "PYTHON": str(fake), "TAG": "h" * 40, "GITHUB_SHA": "h" * 40, **env_extra}
            subprocess.run(["bash", str(ROOT / "scripts/aws_deploy.sh"), *command], env=env, capture_output=True, text=True, timeout=60, check=False)
            calls = (tmp / "calls").read_text() if (tmp / "calls").exists() else ""
        return calls

    def test_it_does_nothing_unless_switched_on(self):
        self.assertNotIn("aws_image_tag.py", self.run_script(["verify"], {}))

    def test_it_asks_the_resolver_with_the_stack_and_the_commit_when_switched_on(self):
        calls = self.run_script(["verify"], {"REUSE_IMAGES": "yes"})
        self.assertIn("aws_image_tag.py resolve --stack sepsis-dev --region ap-southeast-2 --head " + "h" * 40, calls)

    def test_the_chosen_tag_is_the_one_the_commands_use(self):
        calls = self.run_script(["verify"], {"REUSE_IMAGES": "yes"})
        self.assertIn("aws_verify.py --stack sepsis-dev --region ap-southeast-2 --tag reused123", calls)

    def test_a_tag_chosen_by_hand_is_left_alone(self):
        calls = self.run_script(["verify"], {"REUSE_IMAGES": "yes", "TAG": "mine"})
        self.assertNotIn("aws_image_tag.py", calls)
        self.assertIn("--tag mine", calls)

    def test_a_failing_resolver_keeps_the_commit_tag(self):
        calls = self.run_script(["verify"], {"REUSE_IMAGES": "yes"}, resolver_output="", resolver_exit=1)
        self.assertIn("--tag " + "h" * 40, calls)


if __name__ == "__main__":
    unittest.main()
