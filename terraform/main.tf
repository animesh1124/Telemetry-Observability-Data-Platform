terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_iam_role" "lambda_role" {
  name = "${var.project_name}-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Effect = "Allow",
        Principal = { Service = "lambda.amazonaws.com" },
        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_policy" {
  name = "${var.project_name}-policy"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Effect = "Allow",
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ],
        Resource = "*"
      },
      {
        Effect = "Allow",
        Action = [
          "cloudwatch:GetMetricStatistics"
        ],
        Resource = "*"
      },
      {
        Effect = "Allow",
        Action = [
          "lambda:ListFunctions",
          "dynamodb:ListTables",
          "rds:DescribeDBInstances"
        ],
        Resource = "*"
      },
      {
        Effect = "Allow",
        Action = [
          "s3:PutObject"
        ],
        Resource = "arn:aws:s3:::${var.s3_bucket_name}/*"
      }
    ]
  })
}

resource "aws_lambda_function" "telemetry_pipeline" {
  function_name = var.project_name
  role          = aws_iam_role.lambda_role.arn
  runtime       = "python3.11"
  handler       = "telemetry.lambda_handler.handler"
  timeout       = 300
  memory_size   = 512

  filename         = "../build/telemetry_observability_platform.zip"
  source_code_hash = filebase64sha256("../build/telemetry_observability_platform.zip")

  environment {
    variables = {
      AWS_REGION              = var.aws_region
      S3_BUCKET_NAME          = var.s3_bucket_name
      S3_PREFIX               = "telemetry/raw"
      METRIC_LOOKBACK_MINUTES = "15"
      LOG_LEVEL               = "INFO"
    }
  }
}

resource "aws_cloudwatch_event_rule" "every_15_minutes" {
  name                = "${var.project_name}-schedule"
  schedule_expression = "rate(15 minutes)"
}

resource "aws_cloudwatch_event_target" "lambda_target" {
  rule      = aws_cloudwatch_event_rule.every_15_minutes.name
  target_id = "telemetry-pipeline"
  arn       = aws_lambda_function.telemetry_pipeline.arn
}

resource "aws_lambda_permission" "allow_events" {
  statement_id  = "AllowExecutionFromEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.telemetry_pipeline.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.every_15_minutes.arn
}
