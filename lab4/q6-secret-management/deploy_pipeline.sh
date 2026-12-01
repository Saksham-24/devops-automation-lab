#!/usr/bin/env bash
# CI/CD deploy stage: log in with AppRole, fetch secrets, inject as env vars, never print them.
set -euo pipefail

: "${ROLE_ID:?}" "${SECRET_ID:?}" # provided by the CI secret store (e.g. GitHub Actions secrets)

echo "[pipeline] authenticating to vault with AppRole ..."
VAULT_TOKEN=$(bao write -field=token auth/approle/login role_id="$ROLE_ID" secret_id="$SECRET_ID")
export VAULT_TOKEN

TOKEN_INFO=$(bao token lookup -format=json)
TTL=$(python3 -c 'import sys, json; print(json.load(sys.stdin)["data"]["ttl"])' <<< "$TOKEN_INFO")
POLICIES=$(python3 -c 'import sys, json; print(json.load(sys.stdin)["data"]["policies"])' <<< "$TOKEN_INFO")
echo "[pipeline] got short-lived token (ttl ${TTL}s), policies: ${POLICIES}"

REGISTRY_TOKEN=$(bao kv get -field=registry_token secret/pipeline/deploy)
export REGISTRY_TOKEN
echo "[pipeline] REGISTRY_TOKEN loaded into environment (${#REGISTRY_TOKEN} chars, value not printed)"

echo "[pipeline] deploying myapp ..."
python3 app.py

bao token revoke -self >/dev/null && echo "[pipeline] token revoked at end of job"
