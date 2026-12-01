variable "backend_image" {
  description = "Backend container image built by the pipeline (Student A / Laptop A)."
  type        = string
  default     = "YOUR_USERNAME/eventmanager-backend:latest"
}

variable "frontend_image" {
  description = "Frontend container image built by the pipeline (Student B / Laptop B)."
  type        = string
  default     = "YOUR_USERNAME/eventmanager-frontend:latest"
}

variable "laptop_a_ip" {
  description = "LAN or Tailscale IP of Laptop A, injected into VITE_API_BASE_URL."
  type        = string
  default     = "192.168.1.45"
}

variable "backend_replicas" {
  description = "Number of backend pods."
  type        = number
  default     = 2
}

variable "frontend_replicas" {
  description = "Number of frontend pods."
  type        = number
  default     = 2
}
