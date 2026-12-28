import json
import os
from decimal import Decimal

TABLE_NAME = os.environ.get("TABLE_NAME", "Todos")

HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
    "Access-Control-Allow-Methods": "OPTIONS,GET,POST,PUT,DELETE",
}


def response(status_code: int, body: dict | list):
    return {
        "statusCode": status_code,
        "headers": HEADERS,
        "body": json.dumps(body, default=_json_default),
    }


def _json_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Object of type {type(obj)} is not JSON serializable")


def user_id_from_event(event: dict) -> str:
    claims = event.get("requestContext", {}).get("authorizer", {}).get("claims", {})
    user_id = claims.get("sub")
    if not user_id:
        raise ValueError("Missing Cognito sub in authorizer claims")
    return user_id
