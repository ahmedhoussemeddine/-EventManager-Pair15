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

module "backend" {
  source = "./modules/backend"

  backend_image     = var.backend_image
  backend_replicas  = var.backend_replicas
  backend_namespace = var.backend_namespace
}

module "frontend" {
  source = "./modules/frontend"

  frontend_image     = var.frontend_image
  frontend_replicas  = var.frontend_replicas
  frontend_namespace = var.frontend_namespace
  api_base_url       = var.api_base_url
}
