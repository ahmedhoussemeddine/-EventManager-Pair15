output "backend_service_name" {
  value = kubernetes_service.backend_service.metadata[0].name
}

output "sqlite_pvc_name" {
  value = kubernetes_persistent_volume_claim.sqlite_pvc.metadata[0].name
}
