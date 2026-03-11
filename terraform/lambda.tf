resource "aws_lambda_layer_version" "deps_core" {
  layer_name          = "${local.env_prefix}-deps-core"
  s3_bucket           = var.lambda_artifact_bucket
  s3_key              = var.lambda_layer_core_s3_key
  compatible_runtimes = ["python3.12"]
}

resource "aws_lambda_layer_version" "deps_providers" {
  layer_name          = "${local.env_prefix}-deps-providers"
  s3_bucket           = var.lambda_artifact_bucket
  s3_key              = var.lambda_layer_providers_s3_key
  compatible_runtimes = ["python3.12"]
}

resource "aws_lambda_function" "app" {
  function_name = local.env_prefix
  role          = aws_iam_role.lambda.arn
  handler       = "src.api.lambda_handler.handler"
  runtime       = "python3.12"
  s3_bucket     = var.lambda_artifact_bucket
  s3_key        = var.lambda_code_s3_key
  layers = [
    aws_lambda_layer_version.deps_core.arn,
    aws_lambda_layer_version.deps_providers.arn
  ]
  timeout     = var.lambda_timeout_seconds
  memory_size = var.lambda_memory_mb

  environment {
    variables = {
      CHECKPOINT_BACKEND   = "dynamodb"
      DYNAMODB_TABLE       = aws_dynamodb_table.checkpoints.name
      DYNAMODB_REGION      = data.aws_region.current.name
      APP_ENV              = var.environment
      AUTH_MODE            = "passthrough"
      LLM_CONFIG_ENABLED   = "true"
      EHS_API_BASE_URL     = var.ehs_api_base_url
      EHS_AUTH_BASE_URL    = var.ehs_auth_base_url
      EHS_AUTH_TOKEN_PATH  = var.ehs_auth_token_path
      EHS_AUTH_VERIFY_PATH = var.ehs_auth_verify_path
      CORS_ORIGINS         = join(",", var.cors_origins)
    }
  }

  tracing_config {
    mode = "Active"
  }

  depends_on = [
    aws_cloudwatch_log_group.lambda,
    aws_iam_role_policy.lambda_logs,
    aws_iam_role_policy.lambda_dynamodb,
    aws_iam_role_policy.lambda_xray
  ]
}

resource "aws_cloudwatch_log_group" "lambda" {
  name              = "/aws/lambda/${local.env_prefix}"
  retention_in_days = var.log_retention_days
  kms_key_id        = aws_kms_key.logs.arn
}

resource "aws_iam_role" "authorizer" {
  name_prefix = "${local.env_prefix}-authorizer-"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect    = "Allow"
        Principal = { Service = "lambda.amazonaws.com" }
        Action    = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy" "authorizer_logs" {
  name_prefix = "${local.env_prefix}-authorizer-logs-"
  role        = aws_iam_role.authorizer.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:${data.aws_region.current.name}:${data.aws_caller_identity.current.account_id}:log-group:/aws/lambda/${local.env_prefix}-authorizer:*"
      }
    ]
  })
}

resource "aws_lambda_function" "authorizer" {
  function_name = "${local.env_prefix}-authorizer"
  role          = aws_iam_role.authorizer.arn
  handler       = "src.api.authorizer.handler"
  runtime       = "python3.12"
  s3_bucket     = var.lambda_artifact_bucket
  s3_key        = var.lambda_code_s3_key
  layers = [
    aws_lambda_layer_version.deps_core.arn,
    aws_lambda_layer_version.deps_providers.arn
  ]
  timeout     = 10
  memory_size = 256

  environment {
    variables = {
      EHS_AUTH_BASE_URL    = var.ehs_auth_base_url
      EHS_AUTH_TOKEN_PATH  = var.ehs_auth_token_path
      EHS_AUTH_VERIFY_PATH = var.ehs_auth_verify_path
      AUTH_MODE            = "passthrough"
    }
  }

  depends_on = [
    aws_cloudwatch_log_group.authorizer,
    aws_iam_role_policy.authorizer_logs
  ]
}

resource "aws_cloudwatch_log_group" "authorizer" {
  name              = "/aws/lambda/${local.env_prefix}-authorizer"
  retention_in_days = var.log_retention_days
  kms_key_id        = aws_kms_key.logs.arn
}
