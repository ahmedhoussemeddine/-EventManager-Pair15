variable "postgres_namespace" {
  type    = string
  default = "default"
}

variable "postgres_image" {
  type    = string
  default = "postgres:15-alpine"
}

variable "postgres_user" {
  type    = string
  default = "postgres"
}

variable "postgres_password" {
  type      = string
  sensitive = true
  default   = "dbpass123"
}

variable "postgres_db" {
  type    = string
  default = "eventsdb"
}
