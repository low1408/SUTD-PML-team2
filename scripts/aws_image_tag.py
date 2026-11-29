#!/usr/bin/env python3
"""Choose which commit's images a deploy should use, so a change that is not in the images does not rebuild them.

    python scripts/aws_image_tag.py resolve --stack sepsis-dev --region ap-southeast-2 --head <sha> [--scoring]

Images are tagged ``<kind>-<commit>`` and the registries are immutable, so every new commit used to need three new images,
even a commit that only touched workflows or docs. This looks at the registries and picks the newest commit that has *all*
the images, and that differs from ``--head`` in no file that goes into an image (``image_inputs`` in ci/change_rules.json: the
Dockerfile, the requirements, pyproject.toml, README.md and src/sepsis_warning). If there is one, that commit is printed
and the deploy uses its images. If not (the images changed, the stack or the registries do not exist yet, or git cannot
compare), ``--head`` is printed and the deploy builds its own images, as before.

stdout is the tag, nothing else (so a script can read it); the reason goes to stderr. It never fails the deploy: any problem
prints ``--head``. Needs boto3 (not for ``choose``) and the full git history.
"""

import argparse
import os
import subprocess
import sys
from fnmatch import fnmatchcase

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ci_changes  # noqa: E402

KINDS = ("lambda", "training", "tools")
OUTPUT_OF = {"lambda": "LambdaRepositoryUri", "training": "TrainingRepositoryUri", "tools": "ToolsRepositoryUri",
             "scoring": "EcrRepositoryUri"}
LIMIT = 30   # how many candidate commits to compare, newest first


def same(a: str, b: str) -> bool:
    """Commits are written in full or short; they match when one starts with the other."""
    return bool(a) and bool(b) and (a.startswith(b) or b.startswith(a))


def touches_images(files: list[str], rules: dict) -> list[str]:
    patterns = rules["image_inputs"]
    return [f for f in files if any(fnmatchcase(f, pattern) for pattern in patterns)]


def commits_with_all(pushed: dict[str, dict[str, str]]) -> list[str]:
    """Commits that have every kind, newest first. ``pushed`` is {kind: {commit: pushed_at}}."""
    if not pushed or any(not found for found in pushed.values()):
        return []
    common = set.intersection(*(set(found) for found in pushed.values()))
    # the commit's age is when its newest image was pushed; ISO timestamps sort as text
    return sorted(common, key=lambda c: max(found[c] for found in pushed.values()), reverse=True)


def diff_files(base: str, head: str, run=subprocess.run) -> list[str] | None:
    """Files that differ between two commits' trees (two dots: what is different, not what a branch added)."""
    result = run(["git", "diff", "--name-only", base, head], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        return None
    return [line for line in result.stdout.splitlines() if line]


def choose(head: str, pushed: dict[str, dict[str, str]], rules: dict, files_between=diff_files, limit: int = LIMIT):
    """(tag, reason). The tag is a commit that has all the images and the same image inputs as ``head``, else ``head``."""
    candidates = commits_with_all(pushed)
    if not candidates:
        return head, "no commit has all the images yet: building them for this commit"
    for commit in candidates:
        if same(commit, head):
            return head, "the images of this commit already exist"
    blocked = None   # why the newest comparable commit could not be reused
    for commit in candidates[:limit]:
        files = files_between(commit, head)
        if files is None:
            continue   # not in this clone: try an older one
        found = touches_images(files, rules)
        if not found:
            return commit, f"reusing the images of {commit[:7]}: {len(files)} files changed since, none of them in an image"
        if blocked is None:
            shown = ", ".join(found[:4]) + (" ..." if len(found) > 4 else "")
            blocked = f"building new images: {shown} changed since the newest ones ({commit[:7]})"
    return head, blocked or "cannot compare with the existing images (shallow clone?): building them for this commit"


def registry_tags(ecr, repository: str, kind: str) -> dict[str, str]:
    """{commit: pushed_at} for the images of one kind in one registry."""
    found: dict[str, str] = {}
    prefix = f"{kind}-"
    for page in ecr.get_paginator("describe_images").paginate(repositoryName=repository):
        for image in page["imageDetails"]:
            for tag in image.get("imageTags") or []:
                if tag.startswith(prefix) and len(tag) > len(prefix):
                    found[tag[len(prefix):]] = max(found.get(tag[len(prefix):], ""), image["imagePushedAt"].isoformat())
    return found


def resolve(stack: str, region: str, head: str, scoring: bool, rules: dict, session=None, files_between=diff_files):
    import boto3
    session = session or boto3.Session(region_name=region)
    cfn, ecr = session.client("cloudformation"), session.client("ecr")
    try:
        outputs = {o["OutputKey"]: o["OutputValue"]
                   for o in cfn.describe_stacks(StackName=stack)["Stacks"][0].get("Outputs", [])}
    except Exception as err:   # stack missing: nothing to reuse
        return head, f"no stack to read the registries from ({type(err).__name__}): building images for this commit"
    kinds = KINDS + (("scoring",) if scoring else ())
    pushed = {}
    for kind in kinds:
        uri = outputs.get(OUTPUT_OF[kind])
        if not uri:
            return head, f"the stack has no {OUTPUT_OF[kind]} yet: building images for this commit"
        pushed[kind] = registry_tags(ecr, uri.rsplit("/", 1)[-1], kind)
    return choose(head, pushed, rules, files_between)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("resolve")
    one.add_argument("--stack", required=True)
    one.add_argument("--region", required=True)
    one.add_argument("--head", required=True)
    one.add_argument("--scoring", action="store_true", help="the Fargate serving mode also needs the scoring image")
    args = parser.parse_args(argv)
    try:
        tag, reason = resolve(args.stack, args.region, args.head, args.scoring, ci_changes.load_rules())
    except Exception as err:   # never fail a deploy over an optimisation
        tag, reason = args.head, f"could not look at the registries ({type(err).__name__}: {err}): building images for this commit"
    print(f"Images: {reason}", file=sys.stderr)
    print(tag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
