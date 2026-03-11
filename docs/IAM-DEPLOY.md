# IAM permissions for deploy (CircleCI + Terraform)

The IAM user or role whose credentials are stored in the **ehs-ai-terraform-common** context must have at least the permissions in `iam-deploy-policy.json`.

## Setup

1. Create an IAM policy from `iam-deploy-policy.json` (e.g. name `ehs-ai-terraform-deploy`).
2. Attach that policy to the IAM user or role used by CircleCI (the one that provides `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` in **ehs-ai-terraform-common**).

## Resource prefixes

The policy uses **resource prefixes** so permissions are broad on actions but narrow on resources:

| Prefix | Used for |
|--------|----------|
| **ehs-ai-** | Pre-infra: state bucket (e.g. `ehs-ai-agent-terraform-deploy`), any bucket whose name starts with `ehs-ai-`. |
| **ehs-saas-ai-api-** | App stack: Lambda functions/layers, IAM roles, log groups, DynamoDB tables, S3 buckets (e.g. logs). Comes from `var.project_name` + environment. |
| **terraform-state-** | DynamoDB lock table (e.g. `terraform-state-locks`). |

Do not change `project_name` in Terraform if you rely on this policy; or update the policy’s resource ARN patterns to match.

## What it covers

| Area | Purpose |
|------|--------|
| **S3 (ehs-ai-*)** | Pre-infra state bucket: full `s3:*` on buckets and objects whose name starts with `ehs-ai-`. |
| **S3 (ehs-saas-ai-api-*)** | App stack buckets (e.g. logs): full `s3:*` on buckets whose name starts with `ehs-saas-ai-api-`. |
| **Lambda** | Create/update/delete functions and layers; add/remove invoke permissions |
| **IAM** | Create/update/delete roles and inline policies for Lambda (PassRole for Lambda execution) |
| **CloudWatch Logs** | Log groups for Lambda and API Gateway |
| **CloudWatch Alarms** | Metric alarms for Lambda errors/throttles and API 5xx |
| **DynamoDB** | Checkpoints table and optional streams |
| **KMS** | Keys and aliases for DynamoDB and CloudWatch Logs |
| **API Gateway (v2)** | HTTP API, routes, integrations, authorizer, stage, optional custom domain and mapping |
| **WAFv2** | Web ACL and association to the API stage |
| **Route53** | Optional: hosted zone read, record create/update for API subdomain and ACM validation |
| **ACM** | Optional: certificate request and DNS validation for custom domain |
| **STS / read-only** | GetCallerIdentity (Terraform data), EC2 describe for region/availability zones |

Lambda, IAM roles, Logs, DynamoDB and S3 app buckets are restricted by the prefixes above. KMS, API Gateway, WAFv2, Route53, ACM and STS use the permissions needed for the stack (some with `Resource: "*"` where prefix scoping is not practical).

## CI/CD coverage

The same policy covers all pipeline jobs:

| Job | AWS usage | Covered by |
|-----|-----------|------------|
| **build-lambda-artifacts** | `s3 cp` (PutObject) for layer and code zips into state bucket (bucket must exist) | S3PreInfraBuckets |
| **terraform-plan** | Backend: S3 GetObject/PutObject/ListBucket; plan: read-only AWS APIs | Same S3 + all resource statements |
| **terraform-apply** | Backend: S3 read/write; apply: create/update/delete resources | Same |

If you enable Terraform state locking (DynamoDB table via `-backend-config="dynamodb_table=..."`), the DynamoDB statement includes GetItem, PutItem, DeleteItem, ConditionCheckItem on any table (lock table is typically created by pre-infra or manually). No extra CI permissions are required.

## State bucket name

The state bucket must be named with the **ehs-ai-** prefix (e.g. `ehs-ai-agent-terraform-deploy`) so it is allowed by **S3PreInfraBuckets**. Set the same name in the CircleCI context `TF_STATE_BUCKET`.

## No VPC

This policy does not include VPC, subnet, security group, or VPC endpoint permissions; the stack runs Lambdas without VPC.
