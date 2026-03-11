# EHS API - Intelligent Query Agent

AI Agent for querying EHS API data using natural language. The service loads a GET-only OpenAPI spec and exposes a chat endpoint.

Docs: `docs/index.md`

## Configuration

Copy `.env.passthrough` to `.env` and set `EHS_AUTH_BASE_URL`, `EHS_AUTH_TOKEN_PATH`, and DB/LLM config as needed. The API runs in passthrough mode: the frontend signs in via EHS Auth (POST `/auth/login` with email/password); the API uses the returned token for all calls.

Data:
- Place `swagger_more_descriptive_permits.json` in `data/swagger_versions/`.
- For Lambda, the spec can be loaded from S3. See `docs/flows-openapi-spec.md`.

**Installation (Python 3.12):**
```bash
pip install pipenv
pipenv install
```

2. **Configuration:**
Create `.env` from `.env.example`. Set `CORS_ORIGINS` to `*` (default) or a comma-separated list of allowed origins. The API exposes `GET /health` for monitoring.

3. **Data:**
Place `swagger_more_descriptive_permits.json` in `data/swagger_versions/`.

## Local

```bash
pipenv install
pipenv run uvicorn src.api.main:app --reload
```

Browser: `http://localhost:8000`

## Docker

```bash
chmod +x bin/ehs
bin/ehs up
```

This uses `.env.passthrough` (copied to `.env`) and starts the API plus Postgres. Open the app in the browser and sign in with your EHS Auth email/password; the API then works only with that token.

### Troubleshooting: Postgres "password authentication failed for user ehsuser"

This happens when the Postgres data volume was created with different `POSTGRES_USER`/`POSTGRES_PASSWORD` than in your current `.env`. Postgres only sets the password on first initialization; changing `.env` later does not update the existing volume.

**Fix:** Use the same password in `.env` that was used when the volume was first created, or reset the volume so Postgres re-initializes with your current `.env`:

```bash
docker compose -f docker-compose.yml -f docker-compose.postgres.yml down -v
bin/ehs up
```

(`-v` removes the `postgres_data` volume; the next `up` creates a new DB with current `POSTGRES_USER`/`POSTGRES_PASSWORD`/`POSTGRES_DB` from `.env`.)

## CI/CD (CircleCI)

Pipeline in `.circleci/config.yml`:

- **build-and-test**: Pipenv install, pytest, app import check. Runs on every push.
- **build-lambda-artifacts**: Builds Lambda **core/providers layers** (Pipfile deps split) and **code** zip, uploads to S3, then **terraform-plan** and **terraform-apply** deploy Lambda (zip + two layers). Runs on `stage` and `prod`.

Configure the context `aws-terraform` with AWS credentials, Terraform backend (S3 bucket/prefix/region), and `TF_VAR_*` for VPC and subnets. See `.circleci/README.md` for the full list.

## Infrastructure (IaC)

Terraform in `terraform/` provisions the AWS stack (S3 logging bucket, DynamoDB, Lambda with **core/providers layers** for Pipfile libs and **zip** for code, API Gateway, VPC endpoints, CloudWatch alarms, etc.). Lambda default memory is 2048 MB. CI builds both layer zips and code zip and deploys via Terraform. See `terraform/ARCHITECTURE.md` and `.circleci/README.md` for setup.

## Lambda Authorizer (HTTP API)

Terraform provisions a separate Lambda for the authorizer (`ehs-saas-ai-api-<env>-authorizer`) using the same code zip and both layers; handler `src.api.authorizer.handler`. API Gateway uses it as a REQUEST authorizer with identity source `$request.header.Authorization`.

Behavior:
- Reads `Authorization` (or HTTP API `identitySource`)
- Calls `EHS_AUTH_BASE_URL + EHS_AUTH_VERIFY_PATH` to verify the token
- Returns `isAuthorized`. Set `ehs_auth_base_url` and `ehs_auth_verify_path` in Terraform (or tfvars).
