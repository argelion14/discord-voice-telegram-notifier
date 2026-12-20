#!/usr/bin/env bash
set -euo pipefail
image=$1
arch=$2
name="notifier-smoke-$arch-$$"
cleanup() {
  result=$?
  if (( result != 0 )); then
    echo "::error::El contenedor $arch no superó la prueba"
    docker logs "$name" 2>&1 || true
  fi
  docker rm -f "$name" >/dev/null 2>&1 || true
}
trap cleanup EXIT
test "$(docker image inspect -f '{{.Architecture}}' "$image")" = "$arch"
docker run -d --name "$name" --platform "linux/$arch" --pull=never \
  -p 127.0.0.1:8080:8080 -e SMOKE_TEST=1 -e DISCORD_TOKEN=fake \
  -e TELEGRAM_BOT_TOKEN=123:fake -e TELEGRAM_CHAT_ID=-1 "$image"
sleep 3
for attempt in {1..45}; do
  test "$(docker inspect -f '{{.State.Running}}' "$name")" = true
  code=$(curl -s -o /dev/null --max-time 3 -w '%{http_code}' http://127.0.0.1:8080/health || true)
  if [[ "$code" == 200 ]]; then
    test "$(docker inspect -f '{{.State.Running}}' "$name")" = true
    echo "✅ linux/$arch · /health HTTP 200" >> "$GITHUB_STEP_SUMMARY"
    exit 0
  fi
  sleep 2
done
exit 1
