"""Stable DNS names for the MLflow and Evidently services: the template, its wiring in the root stack and the Lambda's behaviour."""

import json
import os
import sys
import types
import unittest
from pathlib import Path

import yaml

CFN = Path(__file__).resolve().parents[1] / "infra" / "cloudformation"


class _Loader(yaml.SafeLoader):
    pass


def _tag(loader, suffix, node):  # CloudFormation tags (!Ref, !Sub, ...) become plain values
    if isinstance(node, yaml.ScalarNode):
        return loader.construct_scalar(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    return loader.construct_mapping(node)


_Loader.add_multi_constructor("!", _tag)


def load(name: str) -> dict:
    return yaml.load((CFN / name).read_text(encoding="utf-8"), Loader=_Loader)


CLUSTER = "arn:aws:ecs:ap-southeast-2:111111111111:cluster/sepsis-dev-training-cluster"
MLFLOW_GROUP = "service:sepsis-dev-mlflow"


class FakeAws:
    """Stands in for boto3 clients; records the Route 53 changes."""

    def __init__(self, ip="3.27.29.205", running=(), record=None):
        self.ip, self.running, self.record, self.changes = ip, list(running), record, []

    def client(self, name):
        return {"route53": self, "ec2": self, "ecs": self}[name]

    def describe_network_interfaces(self, NetworkInterfaceIds):      # noqa: N803 - boto3's names
        return {"NetworkInterfaces": [{"Association": {"PublicIp": self.ip} if self.ip else {}}]}

    def list_tasks(self, cluster, serviceName, desiredStatus):        # noqa: N803
        return {"taskArns": self.running}

    def list_resource_record_sets(self, **_):
        return {"ResourceRecordSets": [self.record] if self.record else []}

    def change_resource_record_sets(self, HostedZoneId, ChangeBatch):     # noqa: N803
        self.changes.append((HostedZoneId, ChangeBatch["Changes"][0]["Action"], ChangeBatch["Changes"][0]["ResourceRecordSet"]))


def handler_with(aws: FakeAws):
    code = load("tools-dns.yaml")["Resources"]["Updater"]["Properties"]["Code"]["ZipFile"]
    fake = types.SimpleNamespace(client=aws.client)
    old_env = {k: os.environ.get(k) for k in ("ZONE_ID", "DNS_SUFFIX", "CLUSTER_ARN", "LABELS")}
    os.environ.update(ZONE_ID="Z123", DNS_SUFFIX="sepsis-dev.example.com.", CLUSTER_ARN=CLUSTER,
                      LABELS=json.dumps({MLFLOW_GROUP: "mlflow", "service:sepsis-dev-evidently-ui": "evidently"}))
    previous = sys.modules.get("boto3")
    sys.modules["boto3"] = fake
    try:
        namespace: dict = {}
        exec(compile(code, "tools-dns-lambda", "exec"), namespace)   # noqa: S102 - the Lambda's own source, from this repo
    finally:
        if previous is None:
            sys.modules.pop("boto3", None)
        else:
            sys.modules["boto3"] = previous
        for key, value in old_env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    return namespace["handler"]


def event(status, group=MLFLOW_GROUP, cluster=CLUSTER):
    return {"detail": {"clusterArn": cluster, "group": group, "lastStatus": status,
                       "attachments": [{"details": [{"name": "subnetId", "value": "subnet-1"},
                                                    {"name": "networkInterfaceId", "value": "eni-1"}]}]}}


class TemplateTests(unittest.TestCase):
    def test_the_rule_watches_exactly_the_services_the_other_templates_create(self):
        rule = load("tools-dns.yaml")["Resources"]["TaskStateRule"]["Properties"]["EventPattern"]["detail"]
        mlflow = load("mlflow-ecs.yaml")["Resources"]["Service"]["Properties"]["ServiceName"]
        evidently = load("evidently-ecs.yaml")["Resources"]["UiService"]["Properties"]["ServiceName"]
        self.assertEqual(sorted(g.replace("${EnvironmentName}", "E") for g in rule["group"]),
                         sorted(f"service:{n.replace('${EnvironmentName}', 'E')}" for n in (mlflow, evidently)))
        self.assertEqual(rule["lastStatus"], ["RUNNING", "STOPPED"])
        labels = load("tools-dns.yaml")["Resources"]["Updater"]["Properties"]["Environment"]["Variables"]["LABELS"]
        self.assertEqual(sorted(json.loads(labels.replace("${EnvironmentName}", "E"))), sorted(g.replace("${EnvironmentName}", "E") for g in rule["group"]))

    def test_the_role_can_change_records_only_in_the_given_zone_and_list_tasks_only_of_this_cluster(self):
        statements = {s["Sid"]: s for s in
                      load("tools-dns.yaml")["Resources"]["UpdaterRole"]["Properties"]["Policies"][0]["PolicyDocument"]["Statement"]}
        zone = statements["ChangeRecordsInThisZoneOnly"]
        self.assertTrue(zone["Resource"].endswith("hostedzone/${HostedZoneId}"))
        self.assertEqual(sorted(zone["Action"]), ["route53:ChangeResourceRecordSets", "route53:ListResourceRecordSets"])
        self.assertEqual(statements["ListRunningTasksOfThisCluster"]["Condition"]["ArnEquals"]["ecs:cluster"], "ClusterArn")
        # The only "*" resources are the two calls that cannot be narrowed.
        wild = sorted(s["Sid"] for s in statements.values() if s["Resource"] == "*")
        self.assertEqual(wild, ["ListRunningTasksOfThisCluster", "ReadTheTaskAddress"])

    def test_the_root_stack_is_off_without_a_hosted_zone_and_needs_a_suffix_with_one(self):
        root = load("root.yaml")
        self.assertEqual(root["Parameters"]["ToolsHostedZoneId"]["Default"], "")
        self.assertEqual(root["Parameters"]["ToolsDnsSuffix"]["Default"], "")
        stack = root["Resources"]["ToolsDns"]
        self.assertEqual((stack["Condition"], stack["Properties"]["TemplateURL"]), ("UseToolsDns", "tools-dns.yaml"))
        self.assertEqual(set(stack["Properties"]["Parameters"]), {"EnvironmentName", "ClusterArn", "HostedZoneId", "DnsSuffix"})
        self.assertIn("ToolsDnsNeedsASuffix", root["Rules"])
        self.assertEqual({"MlflowDnsName", "EvidentlyDnsName"} - set(root["Outputs"]), set())
        self.assertEqual(root["Outputs"]["MlflowDnsName"]["Condition"], "UseToolsDns")
        # dev.json leaves it off.
        params = json.loads((CFN.parents[1] / "infra" / "params" / "dev.json").read_text(encoding="utf-8"))
        self.assertNotIn("ToolsHostedZoneId", params)


class LambdaTests(unittest.TestCase):
    def test_a_started_task_points_its_name_at_its_public_ip(self):
        aws = FakeAws(ip="52.95.110.1")
        result = handler_with(aws)(event("RUNNING"), None)
        self.assertEqual(result, {"set": "mlflow.sepsis-dev.example.com", "ip": "52.95.110.1"})
        zone, action, record = aws.changes[0]
        self.assertEqual((zone, action), ("Z123", "UPSERT"))
        self.assertEqual((record["Name"], record["Type"], record["TTL"], record["ResourceRecords"]),
                         ("mlflow.sepsis-dev.example.com", "A", 30, [{"Value": "52.95.110.1"}]))

    def test_evidently_gets_its_own_name(self):
        aws = FakeAws()
        handler_with(aws)(event("RUNNING", group="service:sepsis-dev-evidently-ui"), None)
        self.assertEqual(aws.changes[0][2]["Name"], "evidently.sepsis-dev.example.com")

    def test_a_task_without_a_public_ip_yet_raises_so_the_event_is_retried(self):
        with self.assertRaisesRegex(RuntimeError, "no public IP"):
            handler_with(FakeAws(ip=None))(event("RUNNING"), None)

    def test_other_services_and_other_clusters_are_ignored(self):
        aws = FakeAws()
        handler = handler_with(aws)
        handler(event("RUNNING", group="service:other"), None)
        handler(event("RUNNING", cluster="arn:aws:ecs:ap-southeast-2:111111111111:cluster/elsewhere"), None)
        self.assertEqual(aws.changes, [])

    def test_a_stopped_task_keeps_the_name_while_another_task_of_the_service_runs(self):
        aws = FakeAws(running=["arn:task/new"], record={"Name": "mlflow.sepsis-dev.example.com.", "Type": "A", "TTL": 30,
                                                       "ResourceRecords": [{"Value": "1.2.3.4"}]})
        self.assertEqual(handler_with(aws)(event("STOPPED"), None), {"kept": "mlflow.sepsis-dev.example.com"})
        self.assertEqual(aws.changes, [])

    def test_the_last_stopped_task_removes_the_name_so_it_never_points_at_a_released_address(self):
        record = {"Name": "mlflow.sepsis-dev.example.com.", "Type": "A", "TTL": 30, "ResourceRecords": [{"Value": "1.2.3.4"}]}
        aws = FakeAws(running=[], record=record)
        self.assertEqual(handler_with(aws)(event("STOPPED"), None), {"removed": "mlflow.sepsis-dev.example.com"})
        self.assertEqual(aws.changes, [("Z123", "DELETE", record)])
        none = FakeAws(running=[], record=None)           # already gone: nothing to delete
        handler_with(none)(event("STOPPED"), None)
        self.assertEqual(none.changes, [])


if __name__ == "__main__":
    unittest.main()
