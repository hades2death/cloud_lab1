import json
import os
import psycopg2

DB_CONFIG = {
    "host": os.environ["DB_HOST"],
    "port": int(os.environ.get("DB_PORT", "5432")),
    "dbname": os.environ["DB_NAME"],
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"],
}

_conn = None


def get_conn():
    global _conn
    if _conn is None or _conn.closed:
        _conn = psycopg2.connect(**DB_CONFIG)
        _conn.autocommit = True
    return _conn


def handler(event, context):
    sensor_id = (event.get("pathParameters") or {}).get("sensor_id")
    params = event.get("queryStringParameters") or {}
    time_from = params.get("from")
    time_to = params.get("to")
    limit = min(int(params.get("limit", "50")), 500)

    conditions = ["sensor_id = %s"]
    values = [sensor_id]

    if time_from:
        conditions.append("measured_at >= %s")
        values.append(time_from)
    if time_to:
        conditions.append("measured_at <= %s")
        values.append(time_to)

    values.append(limit)
    sql = f"""
        SELECT message_id, sensor_id, sensor_type, value, unit,
               normalized_value, is_anomaly, lat, lon, measured_at
        FROM measurements
        WHERE {' AND '.join(conditions)}
        ORDER BY measured_at DESC
        LIMIT %s;
    """

    conn = get_conn()
    with conn.cursor() as cur:
        cur.execute(sql, tuple(values))
        rows = cur.fetchall()

    items = [
        {
            "message_id": r[0],
            "sensor_id": r[1],
            "sensor_type": r[2],
            "value": r[3],
            "unit": r[4],
            "normalized_value": r[5],
            "is_anomaly": r[6],
            "location": {"lat": r[7], "lon": r[8]},
            "measured_at": r[9].isoformat(),
        }
        for r in rows
    ]

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(items),
    }