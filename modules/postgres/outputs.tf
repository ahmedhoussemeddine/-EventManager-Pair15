output "postgres_service_name" {
  value = kubernetes_service.postgres_service.metadata[0].name
}

output "postgres_pvc_name" {
  value = kubernetes_persistent_volume_claim.postgres_pvc.metadata[0].name
}

output "postgres_secret_name" {
  value = kubernetes_secret.postgres_secret.metadata[0].name
}
