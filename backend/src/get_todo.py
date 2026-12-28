import os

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

    todo_id = (event.get("pathParameters") or {}).get("id")
    if not todo_id:
        return response(400, {"error": "id path parameter is required"})

    result = table.get_item(Key={"userId": user_id, "todoId": todo_id})
    item = result.get("Item")
    if not item:
        return response(404, {"error": "Todo not found"})

    return response(200, item)
