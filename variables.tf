variable "backend_image" {
  description = "Container image for the backend deployment"
  type        = string
  default     = "ahmedlbd/eventmanager-backend:latest"
}

variable "backend_replicas" {
  description = "Number of backend replicas"
  type        = number
  default     = 2
}

variable "backend_namespace" {
  description = "Kubernetes namespace for the backend"
  type        = string
  default     = "default"
}

variable "frontend_image" {
  description = "Container image for the frontend deployment"
  type        = string
  default     = "ahmedlbd/eventmanager-frontend:latest"
}

variable "frontend_replicas" {
  description = "Number of frontend replicas"
  type        = number
  default     = 2
}

variable "frontend_namespace" {
  description = "Kubernetes namespace for the frontend"
  type        = string
  default     = "default"
}

variable "api_base_url" {
  description = "Backend API URL reachable from Laptop B"
  type        = string
  default     = "http://localhost:8000"

  validation {
    condition     = can(regex("^https?://[^/]+", var.api_base_url))
    error_message = "Set api_base_url to a reachable backend URL."
  }
}

variable "postgres_user" {
  description = "PostgreSQL username"
  type        = string
  default     = "postgres"
}

variable "postgres_password" {
  description = "PostgreSQL password"
  type        = string
  sensitive   = true
  default     = "dbpass123"
}

variable "postgres_db" {
  description = "PostgreSQL database name"
  type        = string
  default     = "eventsdb"
}