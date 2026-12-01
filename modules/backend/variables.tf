variable "backend_image" {
  description = "Docker image for the Event Manager backend API."
  type        = string
}

variable "backend_replicas" {
  description = "Number of backend pods."
  type        = number
  default     = 2
}
