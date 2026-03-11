# Checkpoint storage

## Postgres
- `CHECKPOINT_BACKEND=postgres`
- Uses `PostgresSaver` for conversation state.
- Requires `POSTGRES_*` variables.
- `init_db` runs on startup to create tables.

## DynamoDB
- `CHECKPOINT_BACKEND=dynamodb`
- Uses `DynamoDBSaver` for conversation state.
- Requires `DYNAMODB_TABLE` and AWS credentials.
- `init_db` is skipped.
