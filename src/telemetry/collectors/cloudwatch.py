from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Iterable

import boto3

from telemetry.config import Settings
from telemetry.logger import get_logger
from telemetry.normalizer import normalize_cloudwatch_metric
from telemetry.models import TelemetryRecord
from telemetry.utils import get_time_window

logger = get_logger(__name__)


@dataclass(frozen=True)
class MetricDefinition:
    namespace: str
    metric_name: str
    dimensions: dict[str, str]
    statistic: str = "Average"
    period: int = 300


class CloudWatchCollector:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = boto3.client("cloudwatch", region_name=settings.aws_region)

    def collect_definitions(self, definitions: Iterable[MetricDefinition]) -> list[TelemetryRecord]:
        start_time, end_time = get_time_window(self.settings.metric_lookback_minutes)
        records: list[TelemetryRecord] = []

        for definition in definitions:
            result = self.client.get_metric_statistics(
                Namespace=definition.namespace,
                MetricName=definition.metric_name,
                Dimensions=[{"Name": k, "Value": v} for k, v in definition.dimensions.items()],
                StartTime=start_time,
                EndTime=end_time,
                Period=definition.period,
                Statistics=[definition.statistic],
            )
            datapoints = sorted(result.get("Datapoints", []), key=lambda item: item["Timestamp"])
            for point in datapoints:
                value = point.get(definition.statistic)
                if value is None:
                    continue
                records.append(
                    normalize_cloudwatch_metric(
                        namespace=definition.namespace,
                        metric_name=definition.metric_name,
                        statistic=definition.statistic,
                        unit=point.get("Unit"),
                        value=float(value),
                        metric_timestamp=point["Timestamp"],
                        region=self.settings.aws_region,
                        dimensions=definition.dimensions,
                    )
                )

        logger.info("Collected %s CloudWatch records", len(records))
        return records
