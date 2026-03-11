# Pre-infra

Resources that must exist **before** the main app stack (`terraform/`). The app stack consumes their outputs (via CircleCI context or Terraform remote state).

**Network:** This project does **not** use a VPC. Lambdas run in the default AWS environment (no vpc_config); no network or ehs_saas outputs are required.

## What the app stack needs

| Source | Output / variable | Used for |
|--------|-------------------|----------|
| Pre-infra or manual | `TF_STATE_BUCKET`, `TF_STATE_PREFIX`, `TF_STATE_REGION` | Terraform backend (state storage). Create the bucket with this pre-infra or manually. |
| Context | `TF_VAR_aws_region` | AWS region. |
| Context | `TF_VAR_ehs_auth_base_url` | EHS Auth base URL (authorizer). |
| Optional | `TF_VAR_route53_zone_id`, `TF_VAR_api_subdomain` | Custom domain (e.g. ia.napsehs.com). |

## This pre-infra (optional)

This Terraform creates only:

- **S3 bucket** for Terraform state (versioning enabled).
- **DynamoDB table** (optional) for state locking.

Run it **once per account/region** (or per state bucket name). Then set in CircleCI context `ehs-ai-terraform-common`:

- `TF_STATE_BUCKET` = `output.state_bucket_name`
- `TF_STATE_REGION` = region
- `TF_STATE_PREFIX` = e.g. `ehs-saas-ai-api/state`
- Optionally `TF_STATE_DYNAMODB_TABLE` = `output.lock_table_name` and pass it in backend config for the main stack.

### Run pre-infra

```bash
cd terraform/pre-infra
terraform init
terraform plan -var="state_bucket_name=my-company-tfstate" -var="aws_region=us-west-1"
terraform apply -var="state_bucket_name=my-company-tfstate" -var="aws_region=us-west-1"
```

Pre-infra state is stored **locally** by default (`terraform.tfstate` in `pre-infra/`). Back it up or move it to a separate bootstrap bucket if you prefer.

## Summary

- **Pre-infra** = state bucket (+ optional lock table). No VPC or ehs_saas dependency.
