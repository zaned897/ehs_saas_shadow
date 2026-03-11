"""
Docstring for src.utils.openapi_loader
"""

import json
import os
from os.path import exists as path_exists
from copy import deepcopy
import boto3
import requests
import logging

from src.config import Config

logger = logging.getLogger(__name__)

def load_and_filter_spec(spec_path: str, server_url: str) -> dict:
    """
    Carga y filtra la especificación OpenAPI utilizando una estrategia de fallback:
    1. URL remota en vivo.
    2. Bucket de AWS S3.
    3. Archivo local.
    """
    spec = None

    force_local = getattr(Config, "FORCE_LOCAL_SWAGGER", False)

    if not force_local:
        remote_url = getattr(
            Config, 
            "OPENAPI_REMOTE_URL", 
            "https://api-staging.napsehs.com/swagger/v1/swagger.json"
        )
        try:
            logger.info(f"Attempting to load live spec from {remote_url}...")
            response = requests.get(remote_url, timeout=5)
            response.raise_for_status()
            spec = response.json()
            logger.info("SUCCESS: Spec loaded from live API.")
        except requests.RequestException as e:
            logger.warning(f"Live API failed ({e}). Trying S3...")
            
            if Config.OPENAPI_S3_BUCKET and Config.OPENAPI_S3_KEY:
                try:
                    logger.info("Attempting to load spec from S3...")
                    spec = load_spec_from_s3()
                    logger.info("SUCCESS: Spec loaded from S3.")
                except Exception as e_s3:
                    logger.warning(f"S3 failed ({e_s3}). Trying local file...")

    if not spec:
        if not path_exists(spec_path):
            logger.error(f"FATAL: Local spec not found at {spec_path}")
            raise FileNotFoundError(f"Local spec not found: {spec_path}")

        logger.info(f"Loading spec from local file: {spec_path}...")
        with open(spec_path, "r", encoding="utf-8") as json_file:
            spec = json.load(json_file)
        logger.info("SUCCESS: Spec loaded from local file.")

    filtered_spec = deepcopy(spec)
    filtered_paths = {}

    for path, methods in spec.get("paths", {}).items():
        if "get" in methods:
            filtered_paths[path] = {"get": methods["get"]}

    filtered_spec["paths"] = filtered_paths
    filtered_spec["servers"] = [{"url": server_url}]

    return to_toon_spec(filtered_spec)

def load_spec_from_s3():
    try:
        if Config.AWS_PROFILE:
            os.environ["AWS_PROFILE"] = Config.AWS_PROFILE
        session_kwargs = {}
        if Config.OPENAPI_S3_REGION:
            session_kwargs["region_name"] = Config.OPENAPI_S3_REGION
        session = boto3.session.Session(**session_kwargs)
        client_kwargs = {}
        if Config.OPENAPI_S3_ENDPOINT_URL:
            client_kwargs["endpoint_url"] = Config.OPENAPI_S3_ENDPOINT_URL
        s3 = session.client("s3", **client_kwargs)
        response = s3.get_object(Bucket=Config.OPENAPI_S3_BUCKET, Key=Config.OPENAPI_S3_KEY)
        body = response["Body"].read()
        return json.loads(body)
    except Exception as e:
        raise RuntimeError(f"Failed to load OpenAPI spec from S3: {e}")

def to_toon_spec(spec: dict):
    if not isinstance(spec, dict):
        return spec

    toon = {
        "openapi": spec.get("openapi", "3.0.0"),
        "info": spec.get("info", {"title": "API", "version": "1.0.0"}),
        "servers": spec.get("servers", []),
        "paths": {}
    }

    for path, methods in spec.get("paths", {}).items():
        toon_methods = {}
        for method, op in methods.items():
            if not isinstance(op, dict):
                continue
            new_op = {}
            if "operationId" in op:
                new_op["operationId"] = op.get("operationId")
            if "summary" in op:
                new_op["summary"] = op.get("summary")
            params = []
            for param in op.get("parameters", []) or []:
                if not isinstance(param, dict):
                    continue
                schema = param.get("schema") or {}
                param_schema = {}
                if "type" in schema:
                    param_schema["type"] = schema.get("type")
                if "format" in schema:
                    param_schema["format"] = schema.get("format")
                if "enum" in schema:
                    param_schema["enum"] = schema.get("enum")
                params.append({
                    "name": param.get("name"),
                    "in": param.get("in"),
                    "required": param.get("required", False),
                    "schema": param_schema
                })
            if params:
                new_op["parameters"] = params
            responses = {}
            for code, resp in (op.get("responses") or {}).items():
                if isinstance(resp, dict):
                    responses[str(code)] = {"description": resp.get("description", "response")}
            if not responses:
                responses["200"] = {"description": "response"}
            new_op["responses"] = responses
            toon_methods[method] = new_op
        if toon_methods:
            toon["paths"][path] = toon_methods

    return toon
    