# Емулятор IoT-датчиків

## Локальний запуск через Docker
```bash
docker build -t iot-emulator .
docker run --rm \
  -e API_URL="https://<API_ID>[.execute-api.eu-central-1.amazonaws.com/prod/ingest](https://.execute-api.eu-central-1.amazonaws.com/prod/ingest)" \
  -e API_KEY="<ТВІЙ_КЛЮЧ>" \
  -e TEMP_INTERVAL_MS=50 \
  -e HUM_INTERVAL_MS=70 \
  -e LIGHT_INTERVAL_MS=90 \
  -e DURATION_SEC=300 \
  iot-emulator