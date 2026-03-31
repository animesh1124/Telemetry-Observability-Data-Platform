# Telemetry & Observability Data Platform

A production-style Python project for collecting AWS native telemetry and application metrics, normalizing them into JSON records, and storing them in Amazon S3 for monitoring, alerting, analytics, and operational automation.

## What this project does

- Collects AWS service metrics from CloudWatch for:
  - Lambda
  - DynamoDB
  - RDS
- Accepts custom application metrics
- Normalizes everything into a common telemetry schema
- Writes newline-delimited JSON (`.jsonl`) datasets to S3
- Is designed to run as an AWS Lambda on a schedule
- Supports local execution for testing

## Suggested architecture

EventBridge Scheduler / Cron
-> Lambda handler
-> Metric collectors
-> Normalizer
-> S3 writer
-> Downstream consumers (Athena / Glue / alerting / dashboards)

## Project structure

```text
telemetry_observability_platform/
├── README.md
├── requirements.txt
├── pyproject.toml
├── src/
│   └── telemetry/
│       ├── __init__.py
│       ├── app.py
│       ├── config.py
│       ├── custom_metrics.py
│       ├── lambda_handler.py
│       ├── logger.py
│       ├── models.py
│       ├── normalizer.py
│       ├── s3_writer.py
│       ├── utils.py
│       └── collectors/
│           ├── __init__.py
│           ├── base.py
│           ├── cloudwatch.py
│           ├── dynamodb.py
│           ├── lambda_metrics.py
│           └── rds.py
├── tests/
│   ├── test_normalizer.py
│   └── test_utils.py
└── terraform/
    ├── main.tf
    ├── variables.tf
    └── outputs.tf
```

## Example environment variables

```bash
AWS_REGION=ap-south-1
S3_BUCKET_NAME=my-telemetry-bucket
S3_PREFIX=telemetry/raw
NAMESPACE_FILTERS=AWS/Lambda,AWS/DynamoDB,AWS/RDS
METRIC_LOOKBACK_MINUTES=15
LOG_LEVEL=INFO
CUSTOM_METRICS_FILE=./sample_custom_metrics.json
```

## Install

```bash
pip install -r requirements.txt
```

## Run locally

```bash
export AWS_REGION=ap-south-1
export S3_BUCKET_NAME=my-telemetry-bucket
python -m telemetry.app
```

## Run tests

```bash
pytest -q
```

## Deployment idea

- Package the code as a Lambda artifact
- Trigger every 15 minutes using EventBridge
- Give Lambda IAM permissions for:
  - `cloudwatch:GetMetricData`
  - `cloudwatch:ListMetrics`
  - `s3:PutObject`
  - `s3:AbortMultipartUpload`
  - `logs:*` as needed

## Extensions you can add

- SQS buffering before processing
- DLQ for failures
- Athena/Glue table automation
- OpenTelemetry export bridge
- Metric anomaly detection
- Partitioning by account / region / service / date
