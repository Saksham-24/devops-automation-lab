#!/usr/bin/env bash
# Local mirror of the GitHub Actions pipeline: each stage is a gate, any failure stops deployment.
set -o pipefail

stage() {
    echo
    echo "===== STAGE: $1 ====="
    shift
    if "$@"; then
        echo "----- PASSED -----"
    else
        echo "----- FAILED: pipeline stopped, DEPLOY BLOCKED -----"
        exit 1
    fi
}

stage "Lint (flake8)" flake8 app --max-line-length=120
stage "Unit tests (gate 1)" python3 -m pytest tests/test_unit.py -v -p no:cacheprovider
stage "Integration tests (gate 2)" python3 -m pytest tests/test_integration.py -v --cov=app --cov-report=term --cov-fail-under=80 -p no:cacheprovider
stage "Deploy" bash -c 'echo "Deploying build $(date +%Y%m%d%H%M%S) to production... done"'
