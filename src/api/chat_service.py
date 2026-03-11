import json
import time

from src.agent.core import build_agent_executor


def run_chat(message, session_id, authorization, model_name=None, temperature=None, override_instructions=None):
    if not message:
        raise ValueError("Message is required")
    if not session_id:
        raise ValueError("Session ID is required")

    start_time = time.time()
    agent_adapter = build_agent_executor(
        model_name=model_name,
        temperature=temperature,
        dynamic_instructions=override_instructions,
        auth_header=authorization
    )

    result = agent_adapter.invoke(
        {"input": message},
        config={"configurable": {"thread_id": session_id}}
    )

    elapsed_ms = int((time.time() - start_time) * 1000)
    return {"output": result.get("output", "No response generated."), "duration_ms": elapsed_ms}


def parse_body(body):
    if body is None or body == "":
        return {}
    if isinstance(body, (bytes, bytearray)):
        body = body.decode("utf-8")
    if isinstance(body, str):
        return json.loads(body)
    if isinstance(body, dict):
        return body
    raise ValueError("Invalid request body")
