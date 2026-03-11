"""
Docstring for src.agent.core
"""

from typing import Optional, Dict, Any
import os
import json
from copy import deepcopy
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_community.agent_toolkits import OpenAPIToolkit
from langchain_community.tools.json.tool import JsonSpec
from langchain_core.messages import HumanMessage, SystemMessage

from psycopg_pool import ConnectionPool

from src.config import settings, Config
from src.auth.token_manager import TokenManager
from src.utils.openapi_loader import load_and_filter_spec
from src.utils.smart_wrapper import SmartRequestsWrapper
from src.agent.prompts import PromptManager
from src.utils.llm_config_client import LLMConfigClient
from src.utils.llm_dispatcher import build_llm
from src.utils.callbacks import AgentThoughtLogger

_db_pool: Optional[ConnectionPool] = None
_dynamo_saver = None
_spec_cache = {}
_agent_cache = {}

def get_db_pool() -> ConnectionPool:
    global _db_pool
    if _db_pool is None:
        conn_str = f"postgresql://{Config.DB_USER}:{Config.DB_PASSWORD}@{Config.DB_HOST}:{Config.DB_PORT}/{Config.DB_NAME}"
        _db_pool = ConnectionPool(conninfo=conn_str, min_size=1, max_size=10)
    return _db_pool

def get_checkpointer():
    global _dynamo_saver
    if Config.CHECKPOINT_BACKEND == "dynamodb":
        if _dynamo_saver is None:
            try:
                from langgraph_dynamodb_checkpoint import DynamoDBSaver
            except Exception as e:
                raise ImportError("DynamoDB saver is not available") from e
            if Config.AWS_PROFILE:
                os.environ["AWS_PROFILE"] = Config.AWS_PROFILE
            kwargs = {}
            if Config.DYNAMODB_REGION:
                kwargs["region_name"] = Config.DYNAMODB_REGION
            if Config.DYNAMODB_ENDPOINT_URL:
                kwargs["endpoint_url"] = Config.DYNAMODB_ENDPOINT_URL
            try:
                _dynamo_saver = DynamoDBSaver(table_name=Config.DYNAMODB_TABLE, **kwargs)
            except TypeError:
                _dynamo_saver = DynamoDBSaver(table_name=Config.DYNAMODB_TABLE)
        return _dynamo_saver
    pool = get_db_pool()
    return PostgresSaver(pool)

def get_spec_dict():
    if Config.OPENAPI_S3_BUCKET and Config.OPENAPI_S3_KEY:
        key = ("s3", Config.OPENAPI_S3_BUCKET, Config.OPENAPI_S3_KEY, settings.base_url)
    else:
        key = ("local", Config.OPENAPI_PATH, settings.base_url)
    cached = _spec_cache.get(key)
    if cached:
        return deepcopy(cached)
    spec_dict = load_and_filter_spec(Config.OPENAPI_PATH, settings.base_url)
    _spec_cache[key] = spec_dict
    return deepcopy(spec_dict)

def _freeze(value):
    if isinstance(value, dict):
        return tuple(sorted((k, _freeze(v)) for k, v in value.items()))
    if isinstance(value, list):
        return tuple(_freeze(v) for v in value)
    return value

def get_agent_cache_key(
    provider: str,
    model_name: str,
    temperature: float,
    api_key: str,
    token: str,
    system_prompt_dynamic: str,
    credentials: Optional[Dict[str, Any]],
):
    return (
        provider,
        model_name,
        temperature,
        api_key,
        token,
        settings.base_url,
        system_prompt_dynamic,
        Config.OPENAPI_PATH,
        json.dumps(_freeze(credentials), sort_keys=True) if credentials else None,
    )

class LangGraphAdapter:
    def __init__(self, graph, config, system_instruction: str):
        self.graph = graph
        self.config = config
        self.system_instruction = system_instruction

    def invoke(self, input_dict: Dict[str, Any], config: Optional[Dict] = None) -> Dict[str, Any]:
        user_msg = input_dict.get("input")
        if not user_msg:
            return {"output": "Error: No input provided"}

        final_config = {**self.config, **(config or {}).get("configurable", {})}

        messages = [
            SystemMessage(content=self.system_instruction),
            HumanMessage(content=user_msg)
        ]

        run_config = {
            "configurable": final_config,
            "callbacks": [AgentThoughtLogger()]
        }

        result = self.graph.invoke(
            {"messages": messages},
            config=run_config
        )

        last_message = result["messages"][-1]
        return {"output": last_message.content}

def build_agent_executor(
    model_name: Optional[str] = None, 
    temperature: Optional[float] = None,
    dynamic_instructions: Optional[str] = None,
    auth_header: Optional[str] = None
) -> LangGraphAdapter:

    llm_config = None
    if Config.LLM_CONFIG_ENABLED:
        llm_config = LLMConfigClient().fetch_configuration(auth_header=auth_header)
        if not llm_config and Config.APP_ENV == "production":
            raise ConnectionError("LLM configuration is required in production")
        if not llm_config:
            if Config.AUTH_MODE == "passthrough":
                raise ValueError(
                    "Remote LLM config could not be loaded. "
                    "Send Authorization header with a valid Bearer token so the server can fetch the config."
                )
            raise ValueError(
                "Remote LLM config could not be loaded. "
                "Check LLM_CONFIG_BASE_URL and LLM_CONFIG_* credentials."
            )
        if "system_prompt_dynamic" in llm_config and llm_config.get("system_prompt_dynamic"):
            settings.system_prompt_dynamic = str(llm_config.get("system_prompt_dynamic"))

    if Config.LLM_CONFIG_ENABLED and llm_config:
        resolved_model_name = str(llm_config.get("model_name") or settings.model_name)
        resolved_temperature = float(llm_config.get("temperature")) if llm_config.get("temperature") is not None else settings.temperature
        resolved_api_key = str(llm_config.get("api_key")) if llm_config.get("api_key") else None
        resolved_provider = str(llm_config.get("provider")).lower() if llm_config.get("provider") else "openai"
        resolved_credentials = llm_config.get("credentials") if llm_config.get("credentials") else None
    else:
        resolved_model_name = settings.model_name
        resolved_temperature = settings.temperature
        resolved_api_key = Config.OPENAI_API_KEY
        resolved_provider = "openai"
        resolved_credentials = None

    if model_name:
        resolved_model_name = model_name
    if temperature is not None:
        resolved_temperature = temperature
    if dynamic_instructions is not None:
        settings.system_prompt_dynamic = str(dynamic_instructions)

    if not resolved_api_key:
        if Config.LLM_CONFIG_ENABLED:
            raise ValueError(
                "Remote LLM config did not return api_key. "
                "Ensure the config endpoint returns api_key or credentials.api_key."
            )
        raise ValueError("OPENAI_API_KEY missing.")

    token = TokenManager().get_token(passthrough_auth_header=auth_header)
    if not token:
        raise ConnectionError("Auth token failed.")

    cache_key = get_agent_cache_key(
        provider=resolved_provider,
        model_name=resolved_model_name,
        temperature=resolved_temperature,
        api_key=resolved_api_key,
        token=token,
        system_prompt_dynamic=settings.system_prompt_dynamic,
        credentials=resolved_credentials,
    )
    cached_agent = _agent_cache.get(cache_key)
    if cached_agent:
        return cached_agent

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    requests_wrapper = SmartRequestsWrapper(headers=headers)
    
    print(f"EHS base URL: {settings.base_url}")
    spec_dict = get_spec_dict()
    json_spec = JsonSpec(dict_=spec_dict, max_value_length=4000)
    
    llm = build_llm(
        provider=resolved_provider,
        model_name=resolved_model_name,
        temperature=resolved_temperature,
        api_key=resolved_api_key,
        credentials=resolved_credentials,
    )
    
    toolkit = OpenAPIToolkit.from_llm(llm, json_spec=json_spec, requests_wrapper=requests_wrapper, allow_dangerous_requests=True)
    tools = toolkit.get_tools()

    sys_prompt = PromptManager.get_system_prompt(dynamic_instructions)

    checkpointer = get_checkpointer()

    graph = create_react_agent(
        model=llm,
        tools=tools,
        checkpointer=checkpointer
    )

    agent = LangGraphAdapter(
        graph=graph, 
        config={"thread_id": "default"},
        system_instruction=sys_prompt
    )
    _agent_cache[cache_key] = agent
    return agent