# Development passthrough flow

## Goal
Use the caller token for all internal API calls in development.

## Requirements
- `AUTH_MODE=passthrough`
- `LLM_CONFIG_ENABLED=true` (if you want dynamic LLM settings)
- Send `Authorization: Bearer <token>` on every `/chat` request

## Flow
1. Client sends `POST /chat` with `Authorization` header.
2. `run_chat()` passes the token to the agent.
3. `TokenManager` reuses the token for internal API calls.
4. Agent executes OpenAPI tools with the same token.
5. Response returns to client.
