# Post-merge incident: “New Chat” / new conversation broken

**Date:** 2026-02-17

## Summary
After merging `feat-remote-config` into `main`, the UI could not reliably start a new conversation (“New Chat”). In parallel, the API contained post-merge wiring issues around runtime configuration (`/config`), and the Windows dev environment could fail to install dependencies due to an outdated lock entry.

## User-facing symptoms
- Clicking **“New Chat”** did not create a fresh session reliably.
- The web UI could fail to load/execute due to JavaScript errors.
- `/config` could return 500s because the server referenced config fields that did not exist.
- `pipenv install` could fail on Windows, and running tests could error during collection.

## Root causes
### 1) Merge-damaged UI JavaScript (session creation)
File: `static/index.html`

Issues introduced by the merge:
- A duplicate declaration of `currentSessionId` (`let` then `const`) caused a syntax error.
- `getOrCreateSessionId()` was referenced but not defined.
- A missing closing brace `}` in `buildAuthHeaders()` accidentally *nested* `createNewSession()` inside it, breaking both auth header construction and session creation.

Impact:
- The script could stop executing early, preventing session initialization and breaking “New Chat”.

### 2) API config object mismatch (`Config` vs runtime LLM settings)
File: `src/api/main.py`

Problem:
- The API used `Config()` for runtime LLM fields like `model_name`, `temperature`, `system_prompt_dynamic`, and `base_url`.
- Those fields actually live in `ServiceSettings` (the `settings` object in `src/config.py`), not in `Config`.

Impact:
- `/config` could raise errors and return 500, and the codebase had inconsistent sources of truth.

### 3) Windows dependency/tooling drift (lock + pytest)
Files: `Pipfile`, `Pipfile.lock`

Problems:
- `Pipfile.lock` contained `uvloop` in a way that could break installs on Windows (uvloop does not support Windows).
- `pytest` was not guaranteed to be installed inside the project venv, so `pipenv run pytest` could end up invoking a global/system pytest and failing on imports.

## Fixes applied
### UI
File: `static/index.html`
- Removed the duplicate/undefined session-id initialization.
- Closed `buildAuthHeaders()` correctly so `createNewSession()` is a top-level function.
- Ensured `initSession()` calls `createNewSession()` when no session is present.

### API
Files: `src/api/main.py`, `src/api/models.py`
- Switched `/config` to read/write from `service_settings` (`from src.config import settings as service_settings`).
- Added `authorization: Optional[str]` to `ChatRequest` to match server fallback behavior.
- Added support to update `base_url` via `ConfigUpdate`.

### Tooling
Files: `Pipfile`, `Pipfile.lock`
- Added `pytest` as a dev dependency.
- Re-locked dependencies on Windows so the lock is compatible.

## Verification
- Tests: `pipenv run pytest -q` (passes)
- Manual: start API (`pipenv run dev`), open the UI at `/`, click “New Chat”, and confirm the displayed session id changes and new messages use the new `session_id`.

## Branch status: was `feat-remote-config` reverted?
No.

- `main` contains the merge commit from `feat-remote-config`.
- After the merge, additional fixes were applied on `main`.
- At the time of writing, the only file-level differences between `main` and `feat-remote-config` are:
  - `src/api/main.py`
  - `src/api/models.py`

So the `feat-remote-config` work was **not reverted**; `main` simply includes post-merge fixes on top.
