import os
import time
import random
import threading
import logging
from datetime import datetime, timezone
import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

API_URL = os.getenv("API_URL", "http://localhost:8000/ingest")
API_KEY = os.getenv("API_KEY", "dev-secret-key")
DURATION_SEC = int(os.getenv("DURATION_SEC", "300"))  # 5 хвилин за замовчуванням

# Частоти у діапазоні 20..100 мс (відповідає обмеженню ЛР3)
SENSORS = [
    {
        "sensor_id": "temp-01",
        "sensor_type": "temperature",
        "unit": "C",
        "interval_ms": max(20, int(os.getenv("TEMP_INTERVAL_MS", "50"))),
        "location": {"lat": 49.8397, "lon": 24.0297},
        "gen": lambda: round(random.uniform(-5.0, 40.0), 2),
    },
    {
        "sensor_id": "hum-01",
        "sensor_type": "humidity",
        "unit": "%",
        "interval_ms": max(20, int(os.getenv("HUM_INTERVAL_MS", "70"))),
        "location": {"lat": 49.8410, "lon": 24.0315},
        "gen": lambda: round(random.uniform(15.0, 98.0), 2),
    },
    {
        "sensor_id": "light-01",
        "sensor_type": "light",
        "unit": "lux",
        "interval_ms": max(20, int(os.getenv("LIGHT_INTERVAL_MS", "90"))),
        "location": {"lat": 49.8380, "lon": 24.0270},
        "gen": lambda: round(random.uniform(0.0, 1200.0), 1),
    },
]

stats_lock = threading.Lock()
stats = {"sent": 0, "errors": 0}
stop_event = threading.Event()


def run_sensor(sensor: dict):
    headers = {"Content-Type": "application/json", "x-api-key": API_KEY}
    interval_sec = sensor["interval_ms"] / 1000.0
    session = requests.Session()

    while not stop_event.is_set():
        start = time.monotonic()
        payload = {
            "sensor_id": sensor["sensor_id"],
            "sensor_type": sensor["sensor_type"],
            "value": sensor["gen"](),
            "unit": sensor["unit"],
            "location": sensor["location"],
            "measured_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        }
        try:
            resp = session.post(API_URL, json=payload, headers=headers, timeout=5)
            with stats_lock:
                if resp.status_code in (200, 202):
                    stats["sent"] += 1
                else:
                    stats["errors"] += 1
                    logging.warning(f"{sensor['sensor_id']} HTTP {resp.status_code}: {resp.text}")
        except Exception as exc:
            with stats_lock:
                stats["errors"] += 1
            logging.error(f"{sensor['sensor_id']} error: {exc}")

        elapsed = time.monotonic() - start
        sleep_time = max(0.0, interval_sec - elapsed)
        if sleep_time > 0:
            time.sleep(sleep_time)


def main():
    logging.info(f"Starting emulator -> {API_URL} for {DURATION_SEC}s")
    threads = [threading.Thread(target=run_sensor, args=(s,), daemon=True) for s in SENSORS]
    for t in threads:
        t.start()

    try:
        end_time = time.monotonic() + DURATION_SEC
        while time.monotonic() < end_time:
            time.sleep(5)
            with stats_lock:
                logging.info(f"Stats | sent={stats['sent']} | errors={stats['errors']}")
    except KeyboardInterrupt:
        logging.info("Stopping emulator by user...")
    finally:
        stop_event.set()
        for t in threads:
            t.join(timeout=2)
        with stats_lock:
            logging.info(f"FINAL | sent={stats['sent']} | errors={stats['errors']}")


if __name__ == "__main__":
    main()