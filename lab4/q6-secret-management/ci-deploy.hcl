# CI/CD pipeline: read deployment credentials, nothing else
path "secret/data/myapp/*" {
  capabilities = ["read"]
}

path "secret/data/pipeline/*" {
  capabilities = ["read"]
}
