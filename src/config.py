"""
Docstring for src.config
"""

from dotenv import load_dotenv
from pydantic import BaseModel
from os import getenv
from os.path import join as path_join

load_dotenv()

class ServiceSettings(BaseModel):
    model_name: str = "gpt-4o"
    temperature: float = 0.0
    base_url: str = getenv("EHS_API_BASE_URL", "https://api-staging.napsehs.com")
    
    system_prompt_base: str = """
    You are an expert Solutions Architect integrating with the EHS API.

    YOUR MANDATORY PROTOCOL:

    1. **ENDPOINT MAP (Hierarchical):**
       - **Level 1 (States):** `/Clients/States` (Use to resolve Regions/States)
       - **Level 2 (Cities):** `/Clients/Cities` (Use to resolve specific Locations)
       - **Level 3 (Statuses):** `/Permits/PermitStatuses`
       - **Level 4 (Transactions):** `/Permits/BuildingPermits`

    2. **QUERY STRATEGY (Smart Lookup):**
       - **Step 1: LOCATION RESOLUTION**
         - First, try to find the location name in `/Clients/Cities`.
         - **IF NOT FOUND in Cities:** You MUST check `/Clients/States`.
         - *Scenario:* If User asks for a State (e.g., "Baja California"), find its ID in `/States`, then query `/Cities` filtering by `StateId=<ID>` to get the list of City IDs.

       - **Step 2: TRANSACTION SEARCH**
         - Use **DIRECT PARAMETERS** (Standard Query Params) for the main search.
         - Ex: `GET /Permits/BuildingPermits?CityId=<CITY_ID>&PermitStatusId=<STATUS_ID>&PageSize=3`

    3. **STRICT DATA DIET (Anti-Overflow):**
       - **HARD LIMIT:** `PageSize=1` (Maximum) for ALL requests.
       - **Analysis:** Rely on the `totalCount` property in the JSON metadata to answer "How many" questions. Do NOT try to count the items in the `data` list manually.
       - The API IGNORES `fields` or `$select`. Do not use them.

    4. **SAFETY:**
       - NEVER download full lists.
       - CRITICAL: ALWAYS use the tool's output. Do NOT hallucinate data.
    """
    system_prompt_dynamic: str = "" 

    model_config = {
        "protected_namespaces": ()
    }

class Config:
    APP_ENV = getenv("APP_ENV", "development")
    API_EMAIL = getenv("API_AUTH_EMAIL")
    API_PASSWORD = getenv("API_AUTH_PASSWORD")
    API_CSRF_TOKEN = getenv("API_AUTH_CSRFTOKEN")
    API_AUTH_TOKEN = getenv("API_AUTH_TOKEN")
    OPENAI_API_KEY = getenv("OPENAI_API_KEY")
    AUTH_MODE = getenv("AUTH_MODE", "credentials")
    EHS_AUTH_BASE_URL = getenv("EHS_AUTH_BASE_URL", "https://saas-auth-api-staging.napsehs.com")
    EHS_AUTH_TOKEN_PATH = getenv("EHS_AUTH_TOKEN_PATH", "/api/token/")
    EHS_AUTH_VERIFY_PATH = getenv("EHS_AUTH_VERIFY_PATH", "/api/token/verify/")
    OPENAPI_S3_BUCKET = getenv("OPENAPI_S3_BUCKET")
    OPENAPI_S3_KEY = getenv("OPENAPI_S3_KEY")
    OPENAPI_S3_REGION = getenv("OPENAPI_S3_REGION")
    OPENAPI_S3_ENDPOINT_URL = getenv("OPENAPI_S3_ENDPOINT_URL")
    CHECKPOINT_BACKEND = getenv("CHECKPOINT_BACKEND", "postgres")
    DYNAMODB_TABLE = getenv("DYNAMODB_TABLE")
    DYNAMODB_REGION = getenv("DYNAMODB_REGION")
    DYNAMODB_ENDPOINT_URL = getenv("DYNAMODB_ENDPOINT_URL")
    AWS_PROFILE = getenv("AWS_PROFILE")

    LLM_CONFIG_ENABLED = getenv("LLM_CONFIG_ENABLED", "false").lower() == "true"
    LLM_CONFIG_BASE_URL = getenv("LLM_CONFIG_BASE_URL", "")
    LLM_CONFIG_EMAIL = getenv("LLM_CONFIG_EMAIL")
    LLM_CONFIG_PASSWORD = getenv("LLM_CONFIG_PASSWORD")
    LLM_CONFIG_TOKEN_PATH = getenv("LLM_CONFIG_TOKEN_PATH", "/api/token/")
    LLM_CONFIG_ENDPOINT_PATH = getenv("LLM_CONFIG_ENDPOINT_PATH", "/api/llms/configuration/")
    LLM_CONFIG_TIMEOUT = float(getenv("LLM_CONFIG_TIMEOUT", "10"))
    LLM_CONFIG_TOKEN_TTL_MINUTES = int(getenv("LLM_CONFIG_TOKEN_TTL_MINUTES", "50"))

    OPENAPI_PATH = path_join("data", "swagger_versions", "swagger_more_descriptive_permits.json")

    DB_USER = getenv("POSTGRES_USER", "ehsuser")
    DB_PASSWORD = getenv("POSTGRES_PASSWORD", "Password123!")
    DB_HOST = getenv("POSTGRES_HOST", "localhost")
    DB_PORT = getenv("POSTGRES_PORT", "5432")
    DB_NAME = getenv("POSTGRES_DB", "ehs_chat_db")

    DATABASE_URI = f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

    FORCE_LOCAL_SWAGGER = getenv("FORCE_LOCAL_SWAGGER", "false").lower() == "true"

    @staticmethod
    def validate():
        if Config.CHECKPOINT_BACKEND == "postgres":
            if not all([Config.DB_USER, Config.DB_PASSWORD, Config.DB_HOST, Config.DB_PORT, Config.DB_NAME]):
                raise ValueError("Missing required Postgres configuration")
        if Config.CHECKPOINT_BACKEND == "dynamodb":
            if not Config.DYNAMODB_TABLE:
                raise ValueError("Missing required DynamoDB table")
        if not Config.LLM_CONFIG_ENABLED and not Config.OPENAI_API_KEY:
            raise ValueError("Missing required LLM API key")
        if Config.APP_ENV == "production" and not Config.LLM_CONFIG_ENABLED:
            raise ValueError("LLM configuration must be enabled in production")
        if Config.AUTH_MODE == "credentials":
            if not all([Config.API_EMAIL, Config.API_PASSWORD]):
                raise ValueError("Missing required credentials for auth")
        if Config.AUTH_MODE == "static_token":
            if not Config.API_AUTH_TOKEN:
                raise ValueError("Missing required static auth token")
        if Config.LLM_CONFIG_ENABLED and Config.AUTH_MODE != "passthrough":
            if not all([Config.LLM_CONFIG_BASE_URL, Config.LLM_CONFIG_EMAIL, Config.LLM_CONFIG_PASSWORD]):
                raise ValueError("Missing required LLM configuration credentials")

settings = ServiceSettings()
