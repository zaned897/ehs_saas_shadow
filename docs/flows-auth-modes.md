# Authentication modes

## credentials
- Service requests a token using email, password, and CSRF token.
- Best for development or internal testing.

## static_token
- Service uses a fixed token from the environment.
- Simple setup, but requires manual rotation.

## passthrough
- Caller provides `Authorization: Bearer <token>`.
- Service reuses the token for internal API calls.
- Best for production behind an authenticated API.
