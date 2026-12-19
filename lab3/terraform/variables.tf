variable "aws_region" {
  description = "AWS регіон"
  type        = string
  default     = "eu-central-1"
}

variable "project_name" {
  description = "Префікс назв ресурсів"
  type        = string
  default     = "cloud-lab3"
}

variable "api_key" {
  description = "Ключ доступу для заголовка x-api-key (передавати через -var або TF_VAR_api_key)"
  type        = string
  sensitive   = true
}

variable "db_name" {
  type    = string
  default = "iotdb"
}

variable "db_user" {
  type    = string
  default = "iotuser"
}

variable "db_password" {
  description = "Пароль БД (передавати через -var або TF_VAR_db_password)"
  type        = string
  sensitive   = true
}