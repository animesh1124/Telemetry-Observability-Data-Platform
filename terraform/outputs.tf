output "lambda_function_name" {
  value = aws_lambda_function.telemetry_pipeline.function_name
}

output "schedule_rule_name" {
  value = aws_cloudwatch_event_rule.every_15_minutes.name
}
