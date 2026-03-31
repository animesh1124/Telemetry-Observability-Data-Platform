from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    aws_region: str = os.getenv("AWS_REGION", "ap-south-1")
    s3_bucket_name: str = os.getenv("S3_BUCKET_NAME", "")
    s3_prefix: str = os.getenv("S3_PREFIX", "telemetry/raw")
    namespace_filters: tuple[str, ...] = tuple(
        item.strip() for item in os.getenv("NAMESPACE_FILTERS", "AWS/Lambda,AWS/DynamoDB,AWS/RDS").split(",") if item.strip()
    )
    metric_lookback_minutes: int = int(os.getenv("METRIC_LOOKBACK_MINUTES", "15"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    custom_metrics_file: str | None = os.getenv("CUSTOM_METRICS_FILE")

    def validate(self) -> None:
        if not self.s3_bucket_name:
            raise ValueError("S3_BUCKET_NAME is required")
