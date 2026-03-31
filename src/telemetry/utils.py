from __future__ import annotations

import gzip
import io
import json
from datetime import datetime, timedelta, timezone
from typing import Iterable

from telemetry.models import TelemetryRecord


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def get_time_window(lookback_minutes: int) -> tuple[datetime, datetime]:
    end_time = utc_now().replace(second=0, microsecond=0)
    start_time = end_time - timedelta(minutes=lookback_minutes)
    return start_time, end_time


def to_jsonl_bytes(records: Iterable[TelemetryRecord], compress: bool = True) -> bytes:
    payload = "\n".join(record.model_dump_json() for record in records).encode("utf-8")
    if not compress:
        return payload

    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb") as gz:
        gz.write(payload)
    return buffer.getvalue()


def safe_json_loads(raw_text: str) -> list[dict]:
    data = json.loads(raw_text)
    if not isinstance(data, list):
        raise ValueError("Custom metrics input must be a list of metric objects")
    return data
