output "api_base_url" {
  description = "Публічна адреса HTTP API"
  value       = aws_apigatewayv2_stage.prod.invoke_url
}

output "ingest_url" {
  description = "Адреса приймача POST /ingest"
  value       = "${aws_apigatewayv2_stage.prod.invoke_url}/ingest"
}

output "sqs_queue_url" {
  value = aws_sqs_queue.iot_queue.url
}

output "rds_endpoint" {
  value = aws_db_instance.iot_postgres.address
}