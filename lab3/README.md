# Лабораторна робота 3: Serverless-опрацювання даних з IoT-сенсорів

## Архітектура
Емулятор датчиків надсилає JSON-вимірювання через REST у приймач (`API Gateway` → `Lambda ingest`), який валідує дані та кладе їх у чергу `Amazon SQS`. Тригер SQS запускає функцію-диспетчер `Lambda processor`, яка обробляє дані за типом датчика й ідемпотентно зберігає їх у `RDS PostgreSQL`. Читання історії виконується через `GET /sensors/{sensor_id}/history` (`API Gateway` → `Lambda history`).

## Публічна адреса приймача
* `POST https://<API_ID>.execute-api.eu-central-1.amazonaws.com/prod/ingest`
* `GET https://<API_ID>.execute-api.eu-central-1.amazonaws.com/prod/sensors/{sensor_id}/history`

## Структура проєкту
* `emulator/` — емулятор 3 типів датчиків (температура, вологість, освітленість) з `Dockerfile` та інструкцією.
* `functions/` — код AWS Lambda (`ingest`, `processor`, `history`).
* `terraform/` — повний опис інфраструктури (`main.tf`, `variables.tf`, `rds.tf`, `queue_and_api.tf`, `lambdas.tf`, `outputs.tf`).
* `docs/` — звіти та схеми:
  * `ARCHITECTURE.md`
  * `INGEST.md`
  * `PROCESSING.md`
  * `DATA.md`