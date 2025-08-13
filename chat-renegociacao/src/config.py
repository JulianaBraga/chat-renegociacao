from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Settings:
    openai_api_key: str
    model_name: str = "gpt-5-nano-2025-08-07"
    temperature: float = 1 # respostas mais determinísticas
    # DynamoDB
    dynamodb_table: str | None = None
    dynamodb_region: str | None = None
    dynamodb_endpoint_url: str | None = None  # para local/testes (ex: localstack)
    dynamodb_ttl_attr: str | None = None
    dynamodb_ttl_seconds: int | None = None


def get_settings() -> Settings:
    api_key = os.getenv("OPENAI_API_KEY", "")
    model_name = os.getenv("MODEL_NAME", "gpt-5-nano-2025-08-07")
    dynamodb_table = os.getenv("DYNAMODB_TABLE", 'chat-renegociacao')
    dynamodb_region = os.getenv("DYNAMODB_REGION", 'us-east-1')
    dynamodb_ttl_attr = os.getenv("DYNAMODB_TTL_ATTR", 'expiresAt')
    ttl_seconds_env = os.getenv("DYNAMODB_TTL_SECONDS", '36000') # 10 horas 
    dynamodb_ttl_seconds = int(ttl_seconds_env) if ttl_seconds_env else None
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY não definido. Configure no ambiente ou no arquivo .env"
        )
    return Settings(
        openai_api_key=api_key,
        model_name=model_name,
        dynamodb_table=dynamodb_table,
        dynamodb_region=dynamodb_region,
        dynamodb_ttl_attr=dynamodb_ttl_attr,
        dynamodb_ttl_seconds=dynamodb_ttl_seconds,
    )

