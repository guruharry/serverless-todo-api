import json
import os
from datetime import datetime, timezone

import boto3
from botocore.exceptions import ClientError

from common import response, user_id_from_event

TABLE_NAME = os.environ.get("TABLE_NAME", "Todos")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

UPDATABLE = {"title", "description", "status", "dueDate"}
ALLOWED_STATUSES = {"pending", "in_progress", "done"}


def lambda_handler(event, context):
    try:
        user_id = user_id_from_event(event)
    except ValueError as e:
        return response(401, {"error": str(e)})

    todo_id = (event.get("pathParameters") or {}).get("id")
    if not todo_id:
        return response(400, {"error": "id path parameter is required"})

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return response(400, {"error": "Invalid JSON body"})

    updates = {k: v for k, v in body.items() if k in UPDATABLE}
    if not updates:
        return response(
            400,
            {"error": f"Provide at least one of: {sorted(UPDATABLE)}"},
        )

    if "status" in updates and updates["status"] not in ALLOWED_STATUSES:
        return response(
            400,
            {"error": f"status must be one of {sorted(ALLOWED_STATUSES)}"},
        )

    updates["updatedAt"] = datetime.now(timezone.utc).isoformat()
    if "status" in updates:
        updates["gsi1pk"] = f"USER#{user_id}#STATUS#{updates['status']}"

    expr_names = {f"#{k}": k for k in updates}
    expr_values = {f":{k}": v for k, v in updates.items()}
    expression = "SET " + ", ".join(f"#{k} = :{k}" for k in updates)

    try:
        result = table.update_item(
            Key={"userId": user_id, "todoId": todo_id},
            UpdateExpression=expression,
            ExpressionAttributeNames=expr_names,
            ExpressionAttributeValues=expr_values,
            ConditionExpression=(
                "attribute_exists(userId) AND attribute_exists(todoId)"
            ),
            ReturnValues="ALL_NEW",
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return response(404, {"error": "Todo not found"})
        raise

    return response(200, result["Attributes"])
