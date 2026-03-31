from __future__ import annotations

from abc import ABC, abstractmethod

from telemetry.models import TelemetryRecord


class BaseCollector(ABC):
    @abstractmethod
    def collect(self) -> list[TelemetryRecord]:
        raise NotImplementedError
