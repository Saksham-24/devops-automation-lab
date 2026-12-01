# Runtime app: read ONLY its own secrets
path "secret/data/myapp/*" {
  capabilities = ["read"]
}
