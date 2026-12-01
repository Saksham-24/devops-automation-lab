terraform {
  required_version = ">= 1.5.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_network" "lab" {
  name = "lab3-tf-network"
}

resource "docker_image" "app" {
  name = "lab3-demo-app:terraform"

  build {
    context = var.app_context
  }
}

resource "docker_container" "app" {
  count = var.replicas
  name  = "lab3-demo-app-${count.index + 1}"
  image = docker_image.app.image_id

  restart = "unless-stopped"

  ports {
    internal = 8080
    external = var.base_host_port + count.index
  }

  networks_advanced {
    name = docker_network.lab.name
  }
}
