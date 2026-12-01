variable "replicas" {
  description = "Number of application container replicas to provision."
  type        = number
  default     = 2

  validation {
    condition     = var.replicas >= 1 && var.replicas <= 5
    error_message = "replicas must be between 1 and 5 for controlled laboratory resource usage."
  }
}

variable "base_host_port" {
  description = "Starting host port mapped to container port 8080."
  type        = number
  default     = 8180
}

variable "app_context" {
  description = "Path to the application Docker build context."
  type        = string
  default     = "../q3-elk-logging"
}
