variable "backend_image" {
  type = string
}

variable "backend_replicas" {
  type    = number
  default = 2
}

variable "backend_namespace" {
  type    = string
  default = "default"
}

variable "postgres_host" {
  type    = string
  default = "postgres-service"
}

variable "postgres_secret_name" {
  type    = string
  default = "postgres-secret"
}
