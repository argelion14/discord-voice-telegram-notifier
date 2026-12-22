#!/usr/bin/env bash
set -euo pipefail

# GitHub-hosted Linux x64 runners. Verify release assets before extracting them.
bin=$(mktemp -d "$RUNNER_TEMP/voz-tools.XXXXXXXX")
for tool in "$@"; do
  case "$tool" in
    trivy)
      asset=aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_Linux-64bit.tar.gz
      sha=c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6 ;;
    gitleaks)
      asset=gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz
      sha=551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb ;;
    syft)
      asset=anchore/syft/releases/download/v1.58.0/syft_1.58.0_linux_amd64.tar.gz
      sha=8bf6b1b9f1cd0b9eaca595f8f4b45f5d2815850a5b0f78d31fac0023772d24e8 ;;
    cosign)
      asset=sigstore/cosign/releases/download/v3.1.7/cosign-linux-amd64
      sha=51c91de4d1a42872db0067b48518175e8cb08f6c1d53c21bdc8cb1c552f53afe ;;
    *) echo "Unknown tool: $tool" >&2; exit 1 ;;
  esac
  curl -fsSL --retry 3 "https://github.com/$asset" -o "$bin/download"
  echo "$sha  $bin/download" | sha256sum --check
  if [[ "$asset" == *.tar.gz ]]; then
    tar -xzf "$bin/download" -C "$bin" "$tool"
  else
    install -m 755 "$bin/download" "$bin/$tool"
  fi
done
echo "$bin" >> "$GITHUB_PATH"
