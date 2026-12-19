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
        with _conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS measurements (
                    message_id TEXT PRIMARY KEY,
                    sensor_id TEXT NOT NULL,
                    sensor_type TEXT NOT NULL,
                    value DOUBLE PRECISION NOT NULL,
                    unit TEXT NOT NULL,
                    normalized_value DOUBLE PRECISION,
                    is_anomaly BOOLEAN NOT NULL DEFAULT FALSE,
                    lat DOUBLE PRECISION NOT NULL,
                    lon DOUBLE PRECISION NOT NULL,
                    measured_at TIMESTAMPTZ NOT NULL,
                    processed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                CREATE INDEX IF NOT EXISTS idx_measurements_sensor_time
                    ON measurements (sensor_id, measured_at DESC);
            """)
    return _conn


def process_by_type(msg: dict):
    stype = msg["sensor_type"]
    val = float(msg["value"])
    is_anomaly = False
    norm_val = val

    if stype == "temperature":
        # Конвертація C -> K та перевірка аномального діапазону
        norm_val = round(val + 273.15, 2)
        is_anomaly = val < -10 or val > 35
    elif stype == "humidity":
        # Перевірка допустимого діапазону вологості
        is_anomaly = val < 20 or val > 90
    elif stype == "light":
        # Перерахунок lux у відносний індекс [0..1] та перевірка аномалії
        norm_val = round(min(val / 1000.0, 1.0), 3)
        is_anomaly = val < 0 or val > 1000
    else:
        raise ValueError(f"Unsupported sensor_type: {stype}")

    return norm_val, is_anomaly


def handler(event, context):
    conn = get_conn()
    with conn.cursor() as cur:
        for record in event.get("Records", []):
            msg_id = record["messageId"]
            msg = json.loads(record["body"])
            norm_val, is_anomaly = process_by_type(msg)

            cur.execute(
                """
                INSERT INTO measurements (
                    message_id, sensor_id, sensor_type, value, unit,
                    normalized_value, is_anomaly, lat, lon, measured_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (message_id) DO NOTHING;
                """,
                (
                    msg_id,
                    msg["sensor_id"],
                    msg["sensor_type"],
                    float(msg["value"]),
                    msg["unit"],
                    norm_val,
                    is_anomaly,
                    float(msg["location"]["lat"]),
                    float(msg["location"]["lon"]),
                    msg["measured_at"],
                ),
            )
    return {"status": "ok", "processed": len(event.get("Records", []))}