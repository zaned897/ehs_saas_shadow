variable "project_name" {
  type        = string
  default     = "ehs-saas-ai-api"
  description = "Project name used for resource naming and tags."
}

variable "environment" {
  type        = string
  description = "Environment name: stage or production."
  validation {
    condition     = contains(["stage", "production"], var.environment)
    error_message = "environment must be stage or production."
  }
}

variable "aws_region" {
  type        = string
  description = "AWS region for all resources."
}

variable "log_retention_days" {
  type        = number
  default     = 90
  description = "Retention in days for CloudWatch Logs; logs are also exported to S3."
}

variable "s3_log_lifecycle_days_to_glacier" {
  type        = number
  default     = 90
  description = "Days after which log objects in the logging bucket transition to Glacier."
}

variable "s3_log_lifecycle_days_to_expire" {
  type        = number
  default     = 365
  description = "Days after which log objects in the logging bucket expire."
}

variable "lambda_memory_mb" {
  type        = number
  default     = 2048
  description = "Lambda function memory in MB. Increase for LangChain/LangGraph workloads."
}

variable "lambda_timeout_seconds" {
  type        = number
  default     = 120
  description = "Lambda function timeout in seconds."
}

variable "lambda_artifact_bucket" {
  type        = string
  default     = ""
  description = "S3 bucket for Lambda code and layer zips. Set by CI; required for zip deployment."
}

variable "lambda_layer_core_s3_key" {
  type        = string
  default     = ""
  description = "S3 key of the core dependencies layer zip. Set by CI."
}

variable "lambda_layer_providers_s3_key" {
  type        = string
  default     = ""
  description = "S3 key of the provider dependencies layer zip. Set by CI."
}

variable "lambda_code_s3_key" {
  type        = string
  default     = ""
  description = "S3 key of the function code zip. Set by CI."
}

variable "enable_dynamodb_streams" {
  type        = bool
  default     = false
  description = "Enable DynamoDB Streams on the checkpoint table for real-time change capture."
}

variable "tags" {
  type        = map(string)
  default     = {}
  description = "Additional tags applied to all resources."
}

variable "allowed_api_cidrs" {
  type        = list(string)
  default     = ["0.0.0.0/0"]
  description = "CIDR blocks allowed to invoke the API (for WAF / resource policy). Use internal CIDRs for private API."
}

variable "ehs_auth_base_url" {
  type        = string
  description = "EHS Auth base URL for the authorizer (token verification)."
  validation {
    condition     = can(regex("^https?://", var.ehs_auth_base_url)) && !can(regex("/api/?$", lower(var.ehs_auth_base_url)))
    error_message = "ehs_auth_base_url must be an http(s) base URL without trailing /api."
  }
}

variable "ehs_api_base_url" {
  type        = string
  description = "EHS API base URL used by the agent OpenAPI server."
}

variable "ehs_auth_token_path" {
  type        = string
  default     = "/api/token/"
  description = "Path for token retrieval on EHS Auth (relative to ehs_auth_base_url)."
  validation {
    condition     = startswith(var.ehs_auth_token_path, "/api/")
    error_message = "ehs_auth_token_path must start with /api/."
  }
}

variable "ehs_auth_verify_path" {
  type        = string
  default     = "/api/token/verify/"
  description = "Path for token verification on EHS Auth (relative to ehs_auth_base_url)."
  validation {
    condition     = startswith(var.ehs_auth_verify_path, "/api/")
    error_message = "ehs_auth_verify_path must start with /api/."
  }
}

variable "route53_zone_id" {
  type        = string
  default     = ""
  description = "Existing Route53 hosted zone ID to create the API subdomain record. Leave empty to skip Route53."
}

variable "api_subdomain" {
  type        = string
  default     = ""
  description = "Subdomain for the API (e.g. ia for ia.napsehs.com). Used with route53_zone_id. ACM certificate is created and validated via DNS in the zone."
}

variable "cors_origins" {
  type        = list(string)
  default     = ["*"]
  description = "Allowed CORS origins for API Gateway and Lambda (e.g. [\"*\"] or [\"https://app.example.com\"])."
}
