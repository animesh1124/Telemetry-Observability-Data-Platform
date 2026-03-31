from __future__ import annotations

from datetime import datetime

import boto3

from telemetry.config import Settings
from telemetry.logger import get_logger
from telemetry.models import TelemetryRecord
from telemetry.utils import to_jsonl_bytes

logger = get_logger(__name__)


class S3TelemetryWriter:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = boto3.client("s3", region_name=settings.aws_region)

    def write(self, records: list[TelemetryRecord], batch_time: datetime) -> str:
        if not records:
            logger.info("No telemetry records to write")
            return ""

        key = self._build_key(batch_time)
        body = to_jsonl_bytes(records, compress=True)

        self.client.put_object(
            Bucket=self.settings.s3_bucket_name,
            Key=key,
            Body=body,
            ContentType="application/json",
            ContentEncoding="gzip",
        )

        logger.info(
            "Wrote %s telemetry records to s3://%s/%s",
            len(records),
            self.settings.s3_bucket_name,
            key,
        )
        return key

    def _build_key(self, batch_time: datetime) -> str:
        return (
            f"{self.settings.s3_prefix}/"
            f"year={batch_time:%Y}/month={batch_time:%m}/day={batch_time:%d}/hour={batch_time:%H}/"
            f"telemetry_{batch_time:%Y%m%dT%H%M%SZ}.jsonl.gz"
        )
