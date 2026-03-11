from typing import Optional, Dict, Any


def build_llm(
    provider: str,
    model_name: str,
    temperature: float,
    api_key: str,
    credentials: Optional[Dict[str, Any]] = None,
):
    normalized = provider.lower()
    creds = credentials or {}

    if normalized == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=model_name, temperature=temperature, api_key=api_key)

    if normalized == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=model_name, temperature=temperature, api_key=api_key)

    if normalized == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(model=model_name, temperature=temperature, api_key=api_key)

    if normalized == "mistral":
        from langchain_mistralai import ChatMistralAI

        return ChatMistralAI(model=model_name, temperature=temperature, api_key=api_key)

    if normalized == "azure_openai":
        from langchain_openai import AzureChatOpenAI

        endpoint = creds.get("azure_endpoint") or creds.get("endpoint") or creds.get("api_base_url")
        api_version = creds.get("api_version")
        deployment = creds.get("deployment") or creds.get("deployment_name") or creds.get("azure_deployment")
        if not endpoint or not api_version or not deployment:
            raise ValueError("Azure OpenAI credentials are incomplete")
        return AzureChatOpenAI(
            azure_endpoint=endpoint,
            api_version=api_version,
            azure_deployment=deployment,
            api_key=api_key,
            temperature=temperature,
        )

    raise ValueError(f"Unsupported LLM provider: {provider}")