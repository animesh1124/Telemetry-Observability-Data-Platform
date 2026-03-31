from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from dateutil.parser import isoparse

from telemetry.config import Settings
from telemetry.logger import get_logger
from telemetry.normalizer import normalize_custom_metric
from telemetry.models import TelemetryRecord
from telemetry.utils import safe_json_loads

logger = get_logger(__name__)


class CustomMetricsLoader:
    def __init__(self, settings: Settings):
        self.settings = settings

    def load(self) -> list[TelemetryRecord]:
        if not self.settings.custom_metrics_file:
            return []

        path = Path(self.settings.custom_metrics_file)
        if not path.exists():
            logger.warning("Custom metrics file not found: %s", path)
            return []

        raw = path.read_text(encoding="utf-8")
        items = safe_json_loads(raw)
        normalized: list[TelemetryRecord] = []

        for item in items:
            item = dict(item)
            item["metric_timestamp"] = _to_datetime(item["metric_timestamp"])
            normalized.append(normalize_custom_metric(item, self.settings.aws_region))

        logger.info("Loaded %s custom metrics", len(normalized))
        return normalized


def _to_datetime(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        return value
    return isoparse(value)
