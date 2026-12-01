variable "frontend_image" {
  description = "Docker image for the Event Manager frontend."
  type        = string
}

variable "frontend_replicas" {
  description = "Number of frontend pods."
  type        = number
  default     = 2
}

variable "laptop_a_ip" {
  description = "LAN or Tailscale IP of Laptop A used by VITE_API_BASE_URL."
  type        = string
}
