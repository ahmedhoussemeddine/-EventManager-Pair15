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
