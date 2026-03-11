# Lambda HTTP API flow

## Components
- HTTP API Gateway
- Custom authorizer
- Lambda handler `src.api.lambda_handler.handler`
- DynamoDB checkpoint storage

## Flow
1. API Gateway receives `POST /chat`.
2. Authorizer validates the token against `EHS_AUTH_BASE_URL + /api/token/verify/`.
3. If authorized, API Gateway invokes Lambda.
4. Lambda reads `Authorization` and calls `run_chat()`.
5. Agent uses the token for internal API requests.
6. Checkpoints are stored in DynamoDB.
