from src.auth.token_manager import TokenManager


def handler(event, context):
    token = None
    identity_source = event.get("identitySource") or []
    if identity_source and isinstance(identity_source, list) and len(identity_source) > 0:
        token = identity_source[0]
    if not token:
        headers = event.get("headers") or {}
        token = headers.get("authorization") or headers.get("Authorization")
    authorized = TokenManager(auth_mode="passthrough").verify_token(token)
    return {
        "isAuthorized": bool(authorized),
        "context": {}
    }
