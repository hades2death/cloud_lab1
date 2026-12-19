import json
import os
import boto3
from datetime import datetime

sqs = boto3.client("sqs")
QUEUE_URL = os.environ["QUEUE_URL"]
API_KEY = os.environ["API_KEY"]
ALLOWED_TYPES = {"temperature", "humidity", "light"}


def _resp(status: int, body: dict):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def handler(event, context):
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    if headers.get("x-api-key") != API_KEY:
        return _resp(401, {"error": "Invalid or missing x-api-key"})

    try:
        data = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return _resp(400, {"error": "Invalid JSON body"})

    required = ("sensor_id", "sensor_type", "value", "unit", "location", "measured_at")
    missing = [f for f in required if f not in data]
    if missing:
        return _resp(400, {"error": f"Missing fields: {', '.join(missing)}"})

    if not isinstance(data["sensor_id"], str) or not data["sensor_id"].strip():
        return _resp(400, {"error": "sensor_id must be a non-empty string"})
    if data["sensor_type"] not in ALLOWED_TYPES:
        return _resp(400, {"error": f"sensor_type must be one of {sorted(ALLOWED_TYPES)}"})
    if not isinstance(data["value"], (int, float)):
        return _resp(400, {"error": "value must be a number"})
    if not isinstance(data["unit"], str) or not data["unit"].strip():
        return _resp(400, {"error": "unit must be a non-empty string"})

    loc = data["location"]
    if not isinstance(loc, dict) or not isinstance(loc.get("lat"), (int, float)) or not isinstance(loc.get("lon"), (int, float)):
        return _resp(400, {"error": "location must contain numeric lat and lon"})

    try:
        datetime.fromisoformat(str(data["measured_at"]).replace("Z", "+00:00"))
    except ValueError:
        return _resp(400, {"error": "measured_at must be valid ISO 8601 UTC timestamp"})

    result = sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=json.dumps(data))
    return _resp(202, {"message_id": result["MessageId"], "status": "accepted"})