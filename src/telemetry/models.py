from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class TelemetryRecord(BaseModel):
    collected_at: datetime = Field(description="Time at which data was collected")
    metric_timestamp: datetime = Field(description="Original metric timestamp")
    source_type: str = Field(description="aws_native or custom_application")
    service: str = Field(description="e.g. lambda, dynamodb, rds, application")
    namespace: str = Field(description="CloudWatch namespace or custom namespace")
    metric_name: str
    statistic: str
    unit: str | None = None
    value: float
    region: str
    account_id: str | None = None
    resource_id: str | None = None
    dimensions: dict[str, str] = Field(default_factory=dict)
    metadata: dict[str, Any] = Field(default_factory=dict)
