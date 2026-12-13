terraform {
  backend "local" {}

  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.20"
    }
  }
}

provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "docker-desktop"
}

module "postgres" {
  source = "./modules/postgres"

  postgres_namespace = var.backend_namespace
  postgres_user      = var.postgres_user
  postgres_password  = var.postgres_password
  postgres_db        = var.postgres_db
}

module "backend" {
  source = "./modules/backend"

  backend_image        = var.backend_image
  backend_replicas     = var.backend_replicas
  backend_namespace    = var.backend_namespace
  postgres_host        = module.postgres.postgres_service_name
  postgres_secret_name = module.postgres.postgres_secret_name
}

module "frontend" {
  source = "./modules/frontend"

  frontend_image     = var.frontend_image
  frontend_replicas  = var.frontend_replicas
  frontend_namespace = var.frontend_namespace
  api_base_url       = var.api_base_url
}
