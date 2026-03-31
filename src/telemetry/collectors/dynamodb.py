from __future__ import annotations

import boto3

from telemetry.collectors.base import BaseCollector
from telemetry.collectors.cloudwatch import CloudWatchCollector, MetricDefinition
from telemetry.config import Settings
from telemetry.models import TelemetryRecord


class DynamoDBMetricsCollector(BaseCollector):
    def __init__(self, settings: Settings):
        self.settings = settings
        self.ddb_client = boto3.client("dynamodb", region_name=settings.aws_region)
        self.cloudwatch_collector = CloudWatchCollector(settings)

    def collect(self) -> list[TelemetryRecord]:
        tables = self.ddb_client.list_tables().get("TableNames", [])
        definitions: list[MetricDefinition] = []

        for table_name in tables:
            dimensions = {"TableName": table_name}
            definitions.extend(
                [
                    MetricDefinition("AWS/DynamoDB", "ConsumedReadCapacityUnits", dimensions, "Sum"),
                    MetricDefinition("AWS/DynamoDB", "ConsumedWriteCapacityUnits", dimensions, "Sum"),
                    MetricDefinition("AWS/DynamoDB", "ReadThrottleEvents", dimensions, "Sum"),
                    MetricDefinition("AWS/DynamoDB", "WriteThrottleEvents", dimensions, "Sum"),
                ]
            )

        return self.cloudwatch_collector.collect_definitions(definitions)
