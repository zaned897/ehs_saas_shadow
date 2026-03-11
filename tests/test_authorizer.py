import sys
from unittest.mock import patch

sys.path.insert(0, ".")


@patch("src.api.authorizer.TokenManager")
def test_authorizer_denies_no_token(mock_tm):
    mock_tm.return_value.verify_token.return_value = None
    from src.api.authorizer import handler
    event = {"headers": {}}
    result = handler(event, None)
    assert result["isAuthorized"] is False


@patch("src.api.authorizer.TokenManager")
def test_authorizer_allows_valid_token(mock_tm):
    mock_tm.return_value.verify_token.return_value = {"sub": "user-1"}
    from src.api.authorizer import handler
    event = {"headers": {"authorization": "Bearer valid-jwt"}}
    result = handler(event, None)
    assert result["isAuthorized"] is True


@patch("src.api.authorizer.TokenManager")
def test_authorizer_uses_identity_source(mock_tm):
    mock_tm.return_value.verify_token.return_value = True
    from src.api.authorizer import handler
    event = {"identitySource": ["Bearer from-identity-source"], "headers": {}}
    result = handler(event, None)
    assert result["isAuthorized"] is True
    mock_tm.return_value.verify_token.assert_called_once()
    call_arg = mock_tm.return_value.verify_token.call_args[0][0]
    assert "Bearer" in call_arg or "from-identity-source" in call_arg
