variable "aws_region" {
  type    = string
  default = "ap-south-1"
}

variable "project_name" {
  type    = string
  default = "telemetry-observability-platform"
}

variable "s3_bucket_name" {
  type = string
}

variable "lambda_s3_key" {
  type = string
}
