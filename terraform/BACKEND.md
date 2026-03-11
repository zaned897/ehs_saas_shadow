# Terraform state (backend)

State is stored in **AWS S3**. The backend is configured at run time via `-backend-config` (CI) or a backend config file (local).

## Where it is stored

| Environment | S3 key |
|-------------|--------|
| stage       | `{TF_STATE_PREFIX}/stage/terraform.tfstate`       |
| production  | `{TF_STATE_PREFIX}/production/terraform.tfstate`   |

Example: if `TF_STATE_BUCKET=my-company-tfstate` and `TF_STATE_PREFIX=ehs-saas-ai-api/state`, then:

- Stage state: `s3://my-company-tfstate/ehs-saas-ai-api/state/stage/terraform.tfstate`
- Production state: `s3://my-company-tfstate/ehs-saas-ai-api/state/production/terraform.tfstate`

## CircleCI

Set in the `ehs-ai-terraform-common` context:

- `TF_STATE_BUCKET`: name of the S3 bucket
- `TF_STATE_PREFIX`: prefix for the state key (e.g. `ehs-saas-ai-api/state`)
- `TF_STATE_REGION`: bucket region

The pipeline builds the key as `$TF_STATE_PREFIX/$ENVIRONMENT/terraform.tfstate` and passes it to `terraform init -backend-config=...`.

## Creating the state bucket (one-time)

**In CI (CircleCI):** The state bucket must already exist. Create it with pre-infra (`terraform/pre-infra`) or manually, then set `TF_STATE_BUCKET` and `TF_STATE_REGION` in the context.

**Option A – AWS CLI**

```bash
BUCKET=your-tfstate-bucket-name
REGION=us-west-1
aws s3api create-bucket --bucket $BUCKET --region $REGION
aws s3api put-bucket-versioning --bucket $BUCKET --versioning-configuration Status=Enabled
```

**Option B – Separate bootstrap Terraform**

Use a small Terraform (or CloudFormation) that only creates the bucket (and optionally a DynamoDB table for state locking). Point this project’s backend at that bucket.

## Optional: state locking (DynamoDB)

To avoid concurrent runs overwriting state, use a DynamoDB table for locking. Create the table, then add to backend config:

- `dynamodb_table = "your-terraform-locks"`

In CI you’d pass it in the `terraform init` step, e.g. `-backend-config="dynamodb_table=your-terraform-locks"`, and add `TF_STATE_DYNAMODB_TABLE` (or similar) to the context if you want it configurable.
