import json
import os
import uuid
from datetime import datetime, timezone

import boto3

from common import response, user_id_from_event

TABLE_NAME = os.environ.get("TABLE_NAME", "Todos")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

ALLOWED_STATUSES = {"pending", "in_progress", "done"}


def lambda_handler(event, context):
    try:
        user_id = user_id_from_event(event)
    except ValueError as e:
        return response(401, {"error": str(e)})

    try:
        body = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return response(400, {"error": "Invalid JSON body"})

    title = (body.get("title") or "").strip()
    if not title:
        return response(400, {"error": "title is required"})

    status = body.get("status", "pending")
    if status not in ALLOWED_STATUSES:
        return response(
            400,
            {"error": f"status must be one of {sorted(ALLOWED_STATUSES)}"},
        )

    now = datetime.now(timezone.utc).isoformat()
    todo_id = str(uuid.uuid4())
    due_date = body.get("dueDate") or ""

    item = {
        "userId": user_id,
        "todoId": todo_id,
        "title": title,
        "description": body.get("description", ""),
        "status": status,
        "dueDate": due_date,
        "createdAt": now,
        "updatedAt": now,
        "gsi1pk": f"USER#{user_id}#STATUS#{status}",
        "gsi1sk": due_date or now,
    }

    table.put_item(Item=item)
    return response(201, item)
