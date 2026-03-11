# OpenAPI spec source

The service loads the OpenAPI spec from local disk in development. If S3 settings are present, it downloads from S3 instead.

## Local
- `OPENAPI_PATH` is used from `src/config.py`
- File: `data/swagger_versions/swagger_more_descriptive_permits.json`

## S3
- `OPENAPI_S3_BUCKET`
- `OPENAPI_S3_KEY`
