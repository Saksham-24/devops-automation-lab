# OpenBao / Vault server configuration
storage "file" {
  path = "./data" # all data encrypted at rest with the barrier key
}

listener "tcp" {
  address     = "127.0.0.1:8200"
  tls_disable = true # lab only - production must use TLS certificates
}

api_addr      = "http://127.0.0.1:8200"
disable_mlock = true
ui            = false
