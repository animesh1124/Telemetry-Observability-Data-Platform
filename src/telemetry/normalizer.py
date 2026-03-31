from __future__ import annotations

from datetime import datetime
from typing import Any

from telemetry.models import TelemetryRecord
from telemetry.utils import utc_now


SERVICE_MAP = {
    "AWS/Lambda": "lambda",
    "AWS/DynamoDB": "dynamodb",
    "AWS/RDS": "rds",
}


def normalize_cloudwatch_metric(
    *,
    namespace: str,
    metric_name: str,
    statistic: str,
    unit: str | None,
    value: float,
    metric_timestamp: datetime,
    region: str,
    dimensions: dict[str, str],
    account_id: str | None = None,
) -> TelemetryRecord:
    service = SERVICE_MAP.get(namespace, namespace.lower().replace("/", "_"))
    resource_id = _infer_resource_id(dimensions)

    return TelemetryRecord(
        collected_at=utc_now(),
        metric_timestamp=metric_timestamp,
        source_type="aws_native",
        service=service,
        namespace=namespace,
        metric_name=metric_name,
        statistic=statistic,
        unit=unit,
        value=float(value),
        region=region,
        account_id=account_id,
        resource_id=resource_id,
        dimensions=dimensions,
        metadata={"pipeline": "cloudwatch_ingestion"},
    )


def normalize_custom_metric(metric: dict[str, Any], region: str) -> TelemetryRecord:
    return TelemetryRecord(
        collected_at=utc_now(),
        metric_timestamp=metric["metric_timestamp"],
        source_type="custom_application",
        service=metric.get("service", "application"),
        namespace=metric.get("namespace", "Custom/Application"),
        metric_name=metric["metric_name"],
        statistic=metric.get("statistic", "Value"),
        unit=metric.get("unit"),
        value=float(metric["value"]),
        region=region,
        account_id=metric.get("account_id"),
        resource_id=metric.get("resource_id"),
        dimensions=metric.get("dimensions", {}),
        metadata=metric.get("metadata", {}),
    )


def _infer_resource_id(dimensions: dict[str, str]) -> str | None:
    preferred_keys = ["FunctionName", "TableName", "DBInstanceIdentifier", "Resource", "ServiceName"]
    for key in preferred_keys:
        if key in dimensions:
            return dimensions[key]
    return None
