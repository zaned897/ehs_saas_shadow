import sys
from unittest.mock import patch

import pytest

sys.path.insert(0, ".")


@patch("src.config.Config.CHECKPOINT_BACKEND", "dynamodb")
@patch("src.config.Config.DYNAMODB_TABLE", "my-table")
@patch("src.config.Config.LLM_CONFIG_ENABLED", True)
@patch("src.config.Config.APP_ENV", "development")
@patch("src.config.Config.AUTH_MODE", "passthrough")
def test_validate_dynamodb_ok():
    from src.config import Config
    Config.validate()


@patch("src.config.Config.CHECKPOINT_BACKEND", "dynamodb")
@patch("src.config.Config.DYNAMODB_TABLE", "")
@patch("src.config.Config.LLM_CONFIG_ENABLED", True)
@patch("src.config.Config.AUTH_MODE", "passthrough")
def test_validate_dynamodb_missing_table():
    from src.config import Config
    with pytest.raises(ValueError, match="DynamoDB table"):
        Config.validate()


@patch("src.config.Config.CHECKPOINT_BACKEND", "dynamodb")
@patch("src.config.Config.DYNAMODB_TABLE", "t")
@patch("src.config.Config.LLM_CONFIG_ENABLED", False)
@patch("src.config.Config.OPENAI_API_KEY", None)
@patch("src.config.Config.APP_ENV", "development")
@patch("src.config.Config.AUTH_MODE", "passthrough")
def test_validate_requires_llm_key_when_not_llm_config():
    from src.config import Config
    with pytest.raises(ValueError, match="LLM API key"):
        Config.validate()
