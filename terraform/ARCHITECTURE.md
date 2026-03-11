# Terraform architecture and design

## Environments

- **stage**: `environment = "stage"`. All resource names use prefix `ehs-saas-ai-api-stage` (logs bucket, Lambda, layer, DynamoDB table, API Gateway, etc.). Use a separate state file (e.g. `state/stage/terraform.tfstate`).
- **production**: `environment = "production"`. Prefix `ehs-saas-ai-api-production`. Use a separate state file (e.g. `state/production/terraform.tfstate`).

CI/CD maps branch `develop` → stage and `main` → production, with separate state keys per environment.

## Pre-infra and network

See **terraform/pre-infra/README.md**. Pre-infra provides the state bucket (and optional lock table). **This project does not use a VPC**: Lambdas run in the default AWS environment (no vpc_config). No ehs_saas network or subnet outputs are required. For custom domain, set Route53 zone and subdomain in CircleCI contexts.

## High-level layout

- **main.tf**: Provider, backend, and data sources (existing VPC, subnets, route tables).
- **variables.tf**: Inputs (VPC id, subnet ids, project name, region, Lambda/image options, retention, etc.).
- **outputs.tf**: API URL, DynamoDB table name, Lambda layer ARNs, log bucket.
- **s3.tf**: Centralized logging S3 bucket (encryption, versioning, lifecycle, self-logging, policies for flow logs and log delivery).
- **kms.tf**: Customer-managed keys for DynamoDB and CloudWatch Logs (with key policies).
- **dynamodb.tf**: Checkpoint table for LangGraph (thread_id, checkpoint_id, TTL, PITR, optional streams).
- **security_groups.tf**: Lambda SG (egress only); VPC endpoints SG (ingress 443 from Lambda).
- **vpc_endpoints.tf**: Gateway endpoints (S3, DynamoDB); interface endpoints (Secrets Manager, Logs, ECR API, ECR DKR).
- **vpc_flow_logs.tf**: VPC Flow Logs to the logging S3 bucket.
- **iam.tf**: Lambda role and least-privilege policies (logs, DynamoDB, X-Ray, VPC).
- **lambda.tf**: Lambda **layers** (`core` and `providers`, each from S3 zip) and Lambda **function** (code zip from S3, handler `src.api.lambda_handler.handler`, runtime Python 3.12, both layers attached). Private subnets, env vars, X-Ray, CloudWatch Log group with KMS. Default memory 2048 MB for LangChain/LangGraph.
- **api_gateway.tf**: HTTP API, Lambda integration, routes (POST /chat, $default), stage, access logging to CloudWatch.
- **cloudfront.tf**: CloudFront distribution in front of HTTP API, WAF (CLOUDFRONT scope), and ACM certificate in us-east-1 for custom domain.

Existing VPC and subnets are reused; no new VPC or NAT is created. Lambda runs in the provided private subnets and uses the existing NAT for outbound internet (EHS API, LLM, etc.).

## Design choices and AWS security practices

1. **Centralized logging (S3)**
   - Single bucket `{project_name}-logs` with SSE-S3, versioning, lifecycle (transition to Glacier, expiration), and public access blocked.
   - Bucket policy: deny non-HTTPS; allow VPC Flow Logs (PutObject + GetBucketAcl) and S3 server access log delivery to a dedicated prefix.
   - Server access logging targets the same bucket under `s3-access-logs/` to satisfy self-logging.

2. **Lambda**
   - Zip deployment (code zip + core/providers layers with split Pipfile deps); minimal IAM (logs, DynamoDB, X-Ray, VPC).
   - Placed in private subnets; egress via NAT for external APIs and via VPC endpoints for AWS services.
   - X-Ray enabled; CloudWatch Log group with KMS encryption and retention. Logs can be exported to the logging bucket via subscription filter or scheduled export (not automated in this code to keep it minimal).

3. **VPC reuse**
   - Only variables: `vpc_id`, `private_subnet_ids`, `public_subnet_ids`. Route tables for private subnets are resolved via data source for gateway endpoints.
   - VPC Flow Logs (ALL traffic) are sent to the centralized S3 bucket under `vpc-flow-logs/`.
   - NACLs are not created; they remain under existing governance.

4. **Security groups**
   - Lambda: no inbound; egress 443 (HTTPS) and 53 (DNS) to support NAT and interface endpoints.
   - VPC endpoints SG: ingress 443 from Lambda SG only.

5. **DynamoDB**
   - Table aligned with LangGraph checkpoint usage: partition key `thread_id`, sort key `checkpoint_id`, TTL attribute `ttl`.
   - Encryption with a customer-managed KMS key; point-in-time recovery enabled; optional streams via variable.
   - Lambda policy scoped to that table (and its key) only. Access is via DynamoDB gateway endpoint in the VPC (no public internet).

6. **API Gateway**
   - HTTP API with Lambda proxy integration and a **custom Lambda authorizer** (EHS token verification). The authorizer Lambda (`src.api.authorizer.handler`) runs on each request, reads the `Authorization` header (or `identitySource` for HTTP API), and calls `TokenManager.verify_token()` against `ehs_auth_base_url` + `ehs_auth_verify_path`. Routes `POST /chat` and `$default` use authorization type CUSTOM; `OPTIONS /chat` has NONE for CORS preflight.
   - TLS only. Access logging to CloudWatch Logs (KMS-encrypted). WAF is applied through CloudFront.

## Passing config to Lambda

- **Environment variables**: `CHECKPOINT_BACKEND`, `DYNAMODB_TABLE`, `DYNAMODB_REGION`, `APP_ENV`, `AUTH_MODE`, `LLM_CONFIG_ENABLED`, `EHS_API_BASE_URL`, `EHS_AUTH_BASE_URL`, `EHS_AUTH_TOKEN_PATH`, `EHS_AUTH_VERIFY_PATH`. These align with `src/config.py`.

## Lambda container image

- Lambda is deployed as a **zip** (application code: src, data, static) plus two **layers** (core and providers dependencies). CI builds all artifacts, uploads them to the state bucket under `artifacts/<project>/<env>/`, and passes the S3 keys to Terraform so the layers and function use them.
- Default memory is 2048 MB for LangChain/LangGraph; override with `lambda_memory_mb` if needed.
- The DynamoDB table name and region are supplied via env and/or secret.

## Backend

- The backend block is left as `backend "s3" {}`. Configure the S3 backend via `-backend-config` or a separate backend config file (bucket, key, region, optional DynamoDB table for state locking).

## Running

1. Copy `terraform.tfvars.example` to `terraform.tfvars` and set `vpc_id`, `private_subnet_ids`, `public_subnet_ids`, and `aws_region`.
2. Initialize: `terraform init -backend-config=...` (if using S3 backend).
3. Plan and apply: `terraform plan`, `terraform apply`.
4. In CI, build-lambda-artifacts runs first and uploads both layer zips and code zip; Terraform then deploys them. For local apply, build and upload the zips and set `lambda_artifact_bucket`, `lambda_layer_core_s3_key`, `lambda_layer_providers_s3_key`, and `lambda_code_s3_key`.
