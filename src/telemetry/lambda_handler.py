from __future__ import annotations

from telemetry.app import run_pipeline


def handler(event, context):
    return run_pipeline()
