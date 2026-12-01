output "application_urls" {
  description = "Accessible local URLs for all provisioned application containers."
  value       = [for idx in range(var.replicas) : "http://localhost:${var.base_host_port + idx}"]
}
