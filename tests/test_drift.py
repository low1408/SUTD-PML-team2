"""Stack drift check: nested stacks are followed, power-workflow differences are expected, real drift fails. No AWS."""

import unittest

from scripts import aws_drift as drift


class Paginator:
    def __init__(self, pages):
        self.pages = pages

    def paginate(self, StackName):  # noqa: N803 - boto3 argument name
        return self.pages[StackName]


class FakeCloudFormation:
    def __init__(self, nested=None, status=None, drifts=None):
        self.nested = nested or {}                     # stack -> nested stack names
        self.status = status or {}                     # stack -> {"DetectionStatus":..., "StackDriftStatus":...}
        self.drifts = drifts or {}
        self.detected = []

    def get_paginator(self, name):
        assert name == "list_stack_resources"
        pages = {}
        for stack in set(self.status) | set(self.nested):
            summaries = [{"ResourceType": "AWS::CloudFormation::Stack", "PhysicalResourceId": n} for n in self.nested.get(stack, [])]
            summaries.append({"ResourceType": "AWS::S3::Bucket", "PhysicalResourceId": "bucket"})
            pages[stack] = [{"StackResourceSummaries": summaries}]
        return Paginator(pages)

    def detect_stack_drift(self, StackName):  # noqa: N803
        self.detected.append(StackName)
        return {"StackDriftDetectionId": StackName}

    def describe_stack_drift_detection_status(self, StackDriftDetectionId):  # noqa: N803
        return self.status[StackDriftDetectionId]

    def describe_stack_resource_drifts(self, StackName, StackResourceDriftStatusFilters):  # noqa: N803
        return {"StackResourceDrifts": self.drifts.get(StackName, [])}


IN_SYNC = {"DetectionStatus": "DETECTION_COMPLETE", "StackDriftStatus": "IN_SYNC"}
DRIFTED = {"DetectionStatus": "DETECTION_COMPLETE", "StackDriftStatus": "DRIFTED"}


def service_drift(path="/DesiredCount"):
    return {"LogicalResourceId": "Mlflow", "ResourceType": "AWS::ECS::Service", "StackResourceDriftStatus": "MODIFIED",
            "PropertyDifferences": [{"PropertyPath": path, "ExpectedValue": "1", "ActualValue": "0"}]}


class DriftTests(unittest.TestCase):
    def run_check(self, cloudformation):
        lines = []
        code = drift.check(cloudformation, "root", out=lines.append, sleep=lambda _: None)
        return code, "\n".join(lines)

    def test_nested_stacks_are_checked_too(self):
        cf = FakeCloudFormation(nested={"root": ["child"], "child": ["grandchild"]},
                                status={"root": IN_SYNC, "child": IN_SYNC, "grandchild": IN_SYNC})
        code, text = self.run_check(cf)
        self.assertEqual((code, cf.detected), (0, ["root", "child", "grandchild"]))
        self.assertIn("ok   grandchild", text)

    def test_a_manual_change_fails_the_check_and_says_what_differs(self):
        change = {"LogicalResourceId": "Bucket", "ResourceType": "AWS::S3::Bucket", "StackResourceDriftStatus": "MODIFIED",
                  "PropertyDifferences": [{"PropertyPath": "/VersioningConfiguration/Status", "ExpectedValue": "Enabled", "ActualValue": "Suspended"}]}
        cf = FakeCloudFormation(status={"root": DRIFTED}, drifts={"root": [change]})
        code, text = self.run_check(cf)
        self.assertEqual(code, 1)
        self.assertIn("DRIFT root: Bucket", text)
        self.assertIn("expected Enabled, actual Suspended", text)

    def test_what_the_power_workflow_does_is_not_drift(self):
        rule = {"LogicalResourceId": "ToolsGroup", "ResourceType": "AWS::EC2::SecurityGroup", "StackResourceDriftStatus": "MODIFIED",
                "PropertyDifferences": [{"PropertyPath": "/SecurityGroupIngress/0", "ExpectedValue": "null",
                                         "ActualValue": '{"Description":"power-allow 203.0.113.7/32"}'}]}
        cf = FakeCloudFormation(status={"root": DRIFTED}, drifts={"root": [service_drift(), rule]})
        code, text = self.run_check(cf)
        self.assertEqual(code, 0)
        self.assertIn("expected, made by the power workflow", text)

    def test_another_service_property_or_a_foreign_rule_is_drift(self):
        foreign = {"LogicalResourceId": "ToolsGroup", "ResourceType": "AWS::EC2::SecurityGroup", "StackResourceDriftStatus": "MODIFIED",
                   "PropertyDifferences": [{"PropertyPath": "/SecurityGroupIngress/0", "ActualValue": '{"CidrIp":"0.0.0.0/0"}'}]}
        for resource in (service_drift("/TaskDefinition"), foreign):
            cf = FakeCloudFormation(status={"root": DRIFTED}, drifts={"root": [resource]})
            self.assertEqual(self.run_check(cf)[0], 1)

    def test_a_detection_that_fails_or_never_finishes_fails_the_check(self):
        failed = {"DetectionStatus": "DETECTION_FAILED", "DetectionStatusReason": "access denied"}
        self.assertEqual(self.run_check(FakeCloudFormation(status={"root": failed}))[0], 1)
        waiting = {"DetectionStatus": "DETECTION_IN_PROGRESS"}
        times = iter(range(0, 10000, 400))
        code = drift.check(FakeCloudFormation(status={"root": waiting}), "root", out=lambda _: None, sleep=lambda _: None,
                           clock=lambda: next(times), timeout=600)
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
