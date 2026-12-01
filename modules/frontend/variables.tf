variable "frontend_image" {
  type = string
}

variable "frontend_replicas" {
  type    = number
  default = 2
}

variable "frontend_namespace" {
  type    = string
  default = "default"
}

variable "api_base_url" {
  type = string
}
