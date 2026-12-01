output "sqlite_pvc_name" {
  value = kubernetes_persistent_volume_claim.sqlite-pvc.metadata[0].name
}

output "backend_deployment_name" {
  value = kubernetes_deployment.backend-deployment.metadata[0].name
}

output "backend_service_name" {
  value = kubernetes_service.backend-service.metadata[0].name
}

output "backend_service_type" {
  value = kubernetes_service.backend-service.spec[0].type
}
