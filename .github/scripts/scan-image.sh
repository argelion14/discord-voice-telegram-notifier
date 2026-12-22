#!/usr/bin/env bash
set -euo pipefail

# Never fall back to a registry image with the same tag.
trivy image --image-src docker --scanners vuln --no-progress \
  --severity HIGH,CRITICAL --format json "$1" | python3 .github/scripts/image-policy.py "$1"
