# LLM configuration flow

## Goal
Load model settings from the configuration API and apply them to the agent.

## Local (development)
1. Set `LLM_CONFIG_ENABLED=true` in the selected `.env` file.
2. Use `AUTH_MODE=passthrough` and send `Authorization: Bearer <token>` on `/chat`.
3. `LLMConfigClient` calls `GET /api/llms/configuration/` using the same token.
4. The response is normalized and passed to the LLM dispatcher.

## Remote (Lambda + HTTP API)
1. API Gateway authorizer validates the token.
2. Lambda handler receives the same `Authorization` header.
3. `LLMConfigClient` calls `GET /api/llms/configuration/` using the token.
4. The response is normalized and applied to the agent.

## Normalization
- `provider`
- `credentials.api_key`
- `model.id` or `model.model_id`
- `model.temperature`
- `personality_prompt`

## Provider selection
`provider` selects the LangChain implementation via the dispatcher:
- `openai`
- `anthropic`
- `groq`
- `azure_openai`
- `mistral`
