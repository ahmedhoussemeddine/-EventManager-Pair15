output "sqlite_pvc_name" {
  description = "PersistentVolumeClaim used by the backend SQLite database."
  value       = module.backend.sqlite_pvc_name
}

output "backend_deployment_name" {
  description = "Name of the backend Deployment."
  value       = module.backend.backend_deployment_name
}

output "backend_service_name" {
  description = "ClusterIP service exposing the backend on port 8000."
  value       = module.backend.backend_service_name
}

output "frontend_deployment_name" {
  description = "Name of the frontend Deployment."
  value       = module.frontend.frontend_deployment_name
}

output "frontend_service_name" {
  description = "LoadBalancer service exposing the frontend on localhost:80."
  value       = module.frontend.frontend_service_name
}

output "frontend_api_base_url" {
  description = "Backend API URL consumed by the frontend on Laptop B."
  value       = module.frontend.api_base_url
}
