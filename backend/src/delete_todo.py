import os

import boto3
from botocore.exceptions import ClientError

from common import response, user_id_from_event

TABLE_NAME = os.environ.get("TABLE_NAME", "Todos")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    try:
        user_id = user_id_from_event(event)
    except ValueError as e:
        return response(401, {"error": str(e)})

    todo_id = (event.get("pathParameters") or {}).get("id")
    if not todo_id:
        return response(400, {"error": "id path parameter is required"})

    try:
        table.delete_item(
            Key={"userId": user_id, "todoId": todo_id},
            ConditionExpression=(
                "attribute_exists(userId) AND attribute_exists(todoId)"
            ),
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return response(404, {"error": "Todo not found"})
        raise

    return response(204, {})
