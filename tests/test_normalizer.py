from datetime import datetime, timezone

from telemetry.normalizer import normalize_cloudwatch_metric


def test_normalize_cloudwatch_metric_maps_common_fields():
    record = normalize_cloudwatch_metric(
        namespace="AWS/Lambda",
        metric_name="Invocations",
        statistic="Sum",
        unit="Count",
        value=10,
        metric_timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        region="ap-south-1",
        dimensions={"FunctionName": "my-fn"},
    )

    assert record.service == "lambda"
    assert record.resource_id == "my-fn"
    assert record.value == 10.0
    assert record.metric_name == "Invocations"
