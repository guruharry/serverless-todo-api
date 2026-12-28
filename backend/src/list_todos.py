import os
from boto3.dynamodb.conditions import Key

import boto3

from common import response, user_id_from_event

TABLE_NAME = os.environ.get("TABLE_NAME", "Todos")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    try:
        user_id = user_id_from_event(event)
    except ValueError as e:
        return response(401, {"error": str(e)})

    status = (event.get("queryStringParameters") or {}).get("status")

    if status:
        result = table.query(
            IndexName="status-index",
            KeyConditionExpression=Key("gsi1pk").eq(f"USER#{user_id}#STATUS#{status}"),
        )
    else:
        result = table.query(
            KeyConditionExpression=Key("userId").eq(user_id),
        )

    items = result.get("Items", [])
    return response(200, {"count": len(items), "items": items})
