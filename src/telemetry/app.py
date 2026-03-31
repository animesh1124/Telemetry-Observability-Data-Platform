from __future__ import annotations

from telemetry.collectors.dynamodb import DynamoDBMetricsCollector
from telemetry.collectors.lambda_metrics import LambdaMetricsCollector
from telemetry.collectors.rds import RDSMetricsCollector
from telemetry.config import Settings
from telemetry.custom_metrics import CustomMetricsLoader
from telemetry.logger import get_logger
from telemetry.s3_writer import S3TelemetryWriter
from telemetry.utils import utc_now

logger = get_logger(__name__)


def run_pipeline() -> dict:
    settings = Settings()
    settings.validate()

    collectors = [
        LambdaMetricsCollector(settings),
        DynamoDBMetricsCollector(settings),
        RDSMetricsCollector(settings),
    ]

    all_records = []
    for collector in collectors:
        try:
            all_records.extend(collector.collect())
        except Exception as exc:  # pragma: no cover - runtime safety path
            logger.exception("Collector failed: %s", exc)

    all_records.extend(CustomMetricsLoader(settings).load())

    batch_time = utc_now()
    key = S3TelemetryWriter(settings).write(all_records, batch_time)

    summary = {
        "status": "success",
        "record_count": len(all_records),
        "s3_key": key,
        "batch_time": batch_time.isoformat(),
    }
    logger.info("Pipeline summary: %s", summary)
    return summary


if __name__ == "__main__":
    print(run_pipeline())
