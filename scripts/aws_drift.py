#!/usr/bin/env python3
"""Check a deployment for drift: resources changed by hand in the console or the CLI since CloudFormation made them.

    python scripts/aws_drift.py --stack sepsis-dev --region ap-southeast-2

The root stack and every nested stack under it are checked (CloudFormation does not follow nested stacks on its own). A resource
that was edited or deleted outside CloudFormation is printed with the properties that differ, and the exit code is 1.

Two kinds of difference are expected and do not fail the check, because the power workflow makes them on purpose:

* an ECS service's ``DesiredCount`` (``power stop`` sets it to 0 and ``power start`` restores it),
* a security group rule the power workflow opened for your address (its description starts with ``power-allow``).

Needs ``cloudformation:DetectStackDrift``, ``DescribeStackDriftDetectionStatus``, ``DescribeStackResourceDrifts`` and
``ListStackResources`` (the default deploy role is an administrator and has them; add them to a scoped role).
"""

import argparse
import sys
import time

RULE_PREFIX = "power-allow"


def stack_names(cloudformation, root: str) -> list[str]:
    """The root stack and its nested stacks, depth first, each once."""
    seen: list[str] = []
    todo = [root]
    while todo:
        name = todo.pop(0)
        if name in seen:
            continue
        seen.append(name)
        paginator = cloudformation.get_paginator("list_stack_resources")
        for page in paginator.paginate(StackName=name):
            for item in page.get("StackResourceSummaries", []):
                if item.get("ResourceType") == "AWS::CloudFormation::Stack" and item.get("PhysicalResourceId"):
                    todo.append(item["PhysicalResourceId"])
    return seen


def detect(cloudformation, stack: str, timeout: float = 600, interval: float = 5, sleep=time.sleep, clock=time.monotonic) -> dict:
    """Start drift detection for one stack and wait for it. Returns the status dictionary."""
    detection = cloudformation.detect_stack_drift(StackName=stack)["StackDriftDetectionId"]
    deadline = clock() + timeout
    while True:
        status = cloudformation.describe_stack_drift_detection_status(StackDriftDetectionId=detection)
        if status["DetectionStatus"] != "DETECTION_IN_PROGRESS":
            return status
        if clock() > deadline:
            return {"DetectionStatus": "DETECTION_FAILED", "DetectionStatusReason": f"no answer after {timeout:.0f} seconds"}
        sleep(interval)


def expected(resource: dict) -> bool:
    """A drift the power workflow causes on purpose: every differing property is one of the two known ones."""
    differences = resource.get("PropertyDifferences") or []
    if not differences:
        return False
    kind = resource.get("ResourceType")
    for difference in differences:
        path = difference.get("PropertyPath", "")
        if kind == "AWS::ECS::Service" and path == "/DesiredCount":
            continue
        if kind == "AWS::EC2::SecurityGroup" and path.startswith("/SecurityGroupIngress") and RULE_PREFIX in str(difference.get("ActualValue", "")):
            continue
        return False
    return True


def drifted_resources(cloudformation, stack: str) -> list[dict]:
    resources, token = [], None
    while True:
        kwargs = {"StackName": stack, "StackResourceDriftStatusFilters": ["MODIFIED", "DELETED"]}
        if token:
            kwargs["NextToken"] = token
        page = cloudformation.describe_stack_resource_drifts(**kwargs)
        resources += page.get("StackResourceDrifts", [])
        token = page.get("NextToken")
        if not token:
            return resources


def check(cloudformation, root: str, out=print, **options) -> int:
    failed = 0
    for stack in stack_names(cloudformation, root):
        status = detect(cloudformation, stack, **options)
        if status["DetectionStatus"] != "DETECTION_COMPLETE":
            out(f"FAIL {stack}: drift detection {status['DetectionStatus']}: {status.get('DetectionStatusReason', '')}")
            failed += 1
            continue
        if status.get("StackDriftStatus") != "DRIFTED":
            out(f"ok   {stack}: {status.get('StackDriftStatus', 'unknown').lower()}")
            continue
        real = []
        for resource in drifted_resources(cloudformation, stack):
            label = f"{resource.get('LogicalResourceId')} ({resource.get('ResourceType')}) {resource.get('StackResourceDriftStatus')}"
            if expected(resource):
                out(f"note {stack}: {label}: expected, made by the power workflow")
                continue
            real.append(label)
            out(f"DRIFT {stack}: {label}")
            for difference in resource.get("PropertyDifferences") or []:
                out(f"      {difference.get('PropertyPath')}: expected {difference.get('ExpectedValue')}, actual {difference.get('ActualValue')}")
        if real:
            failed += 1
        else:
            out(f"ok   {stack}: only differences the power workflow makes on purpose")
    if failed:
        out(f"{failed} stack(s) drifted or could not be checked. Fix the resource in CloudFormation (update the template) or undo the manual change.")
    return 1 if failed else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--stack", required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--timeout", type=float, default=600)
    args = parser.parse_args(argv)
    import boto3

    return check(boto3.Session(region_name=args.region).client("cloudformation"), args.stack, timeout=args.timeout)


if __name__ == "__main__":
    sys.exit(main())
