from __future__ import annotations

import boto3

from telemetry.collectors.base import BaseCollector
from telemetry.collectors.cloudwatch import CloudWatchCollector, MetricDefinition
from telemetry.config import Settings
from telemetry.models import TelemetryRecord


class RDSMetricsCollector(BaseCollector):
    def __init__(self, settings: Settings):
        self.settings = settings
        self.rds_client = boto3.client("rds", region_name=settings.aws_region)
        self.cloudwatch_collector = CloudWatchCollector(settings)

    def collect(self) -> list[TelemetryRecord]:
        db_instances = self.rds_client.describe_db_instances().get("DBInstances", [])
        definitions: list[MetricDefinition] = []

        for db in db_instances:
            identifier = db["DBInstanceIdentifier"]
            dimensions = {"DBInstanceIdentifier": identifier}
            definitions.extend(
                [
                    MetricDefinition("AWS/RDS", "CPUUtilization", dimensions, "Average"),
                    MetricDefinition("AWS/RDS", "DatabaseConnections", dimensions, "Average"),
                    MetricDefinition("AWS/RDS", "FreeStorageSpace", dimensions, "Average"),
                    MetricDefinition("AWS/RDS", "ReadLatency", dimensions, "Average"),
                    MetricDefinition("AWS/RDS", "WriteLatency", dimensions, "Average"),
                ]
            )

        return self.cloudwatch_collector.collect_definitions(definitions)
