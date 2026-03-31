from __future__ import annotations

import boto3

from telemetry.collectors.base import BaseCollector
from telemetry.collectors.cloudwatch import CloudWatchCollector, MetricDefinition
from telemetry.config import Settings
from telemetry.models import TelemetryRecord


class LambdaMetricsCollector(BaseCollector):
    def __init__(self, settings: Settings):
        self.settings = settings
        self.lambda_client = boto3.client("lambda", region_name=settings.aws_region)
        self.cloudwatch_collector = CloudWatchCollector(settings)

    def collect(self) -> list[TelemetryRecord]:
        functions = self.lambda_client.list_functions().get("Functions", [])
        definitions: list[MetricDefinition] = []

        for function in functions:
            function_name = function["FunctionName"]
            dimensions = {"FunctionName": function_name}
            definitions.extend(
                [
                    MetricDefinition("AWS/Lambda", "Invocations", dimensions, "Sum"),
                    MetricDefinition("AWS/Lambda", "Errors", dimensions, "Sum"),
                    MetricDefinition("AWS/Lambda", "Duration", dimensions, "Average"),
                    MetricDefinition("AWS/Lambda", "Throttles", dimensions, "Sum"),
                ]
            )

        return self.cloudwatch_collector.collect_definitions(definitions)
