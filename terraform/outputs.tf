output "environment" {
  description = "Deployment environment (stage or production)."
  value       = var.environment
}

output "api_endpoint" {
  description = "HTTP API Gateway default invoke URL."
  value       = aws_apigatewayv2_stage.default.invoke_url
}

output "api_id" {
  description = "HTTP API Gateway ID."
  value       = aws_apigatewayv2_api.http.id
}

output "dynamodb_table_name" {
  description = "DynamoDB checkpoint table name."
  value       = aws_dynamodb_table.checkpoints.name
}

output "dynamodb_table_arn" {
  description = "DynamoDB checkpoint table ARN."
  value       = aws_dynamodb_table.checkpoints.arn
}

output "logs_bucket_name" {
  description = "Centralized logging S3 bucket name."
  value       = aws_s3_bucket.logs.id
}

output "logs_bucket_arn" {
  description = "Centralized logging S3 bucket ARN."
  value       = aws_s3_bucket.logs.arn
}

output "lambda_function_name" {
  description = "Lambda function name."
  value       = aws_lambda_function.app.function_name
}

output "lambda_function_arn" {
  description = "Lambda function ARN."
  value       = aws_lambda_function.app.arn
}

output "lambda_layer_core_arn" {
  description = "Lambda core dependencies layer ARN."
  value       = aws_lambda_layer_version.deps_core.arn
}

output "lambda_layer_providers_arn" {
  description = "Lambda provider dependencies layer ARN."
  value       = aws_lambda_layer_version.deps_providers.arn
}

output "lambda_authorizer_name" {
  description = "Lambda authorizer function name (EHS token verification)."
  value       = aws_lambda_function.authorizer.function_name
}

output "chat_url" {
  description = "Full URL for POST /chat."
  value       = "${aws_apigatewayv2_stage.default.invoke_url}chat"
}

output "api_custom_domain_url" {
  description = "Custom domain URL for the API when Route53 (and optional certificate) are configured (e.g. https://ia.napsehs.com)."
  value       = local.enable_custom_domain ? "https://${local.api_fqdn}" : null
}

output "cloudfront_domain_name" {
  description = "CloudFront distribution domain in front of HTTP API."
  value       = aws_cloudfront_distribution.api.domain_name
}
