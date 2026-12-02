#!/usr/bin/env bash
# Disposable Home Assistant container for testing installation of this
# integration. All state lives in the git-ignored .dev/ directory.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEV_DIR="$ROOT/.dev"
CONFIG_DIR="$DEV_DIR/config"
SNAPSHOT_DIR="$DEV_DIR/config.snapshot"

NAME="${HA_TEST_NAME:-recurring-reminders-ha-test}"
IMAGE="${HA_TEST_IMAGE:-ghcr.io/home-assistant/home-assistant:stable}"
PORT="${HA_TEST_PORT:-8123}"
TZ_VALUE="${TZ:-UTC}"

usage() {
  cat <<EOF
Usage: scripts/dev-ha.sh <command>

  up         Create (if needed) and start the test container
  snapshot   Save the current state (e.g. after onboarding)
  reset      Wipe the state and restore the snapshot, or start empty
  logs       Follow the container logs
  down       Stop and remove the container, keeping the state
  destroy    Remove the container and delete all of .dev/

Environment: HA_TEST_PORT (default 8123), HA_TEST_IMAGE, HA_TEST_NAME, TZ.
EOF
}

require_docker() {
  docker info >/dev/null 2>&1 || { echo "docker is required and must be usable by your user" >&2; exit 1; }
}

# The container writes as root, so files are removed from inside a container.
wipe() {
  local target="$1"
  [ -d "$target" ] || return 0
  docker run --rm --entrypoint sh -v "$target:/target" "$IMAGE" \
    -c 'find /target -mindepth 1 -delete'
  rmdir "$target"
}

copy_dir() {
  docker run --rm --entrypoint sh -v "$1:/from:ro" -v "$2:/to" "$IMAGE" \
    -c 'cp -a /from/. /to/'
}

remove_container() {
  docker rm -f "$NAME" >/dev/null 2>&1 || true
}

wait_ready() {
  echo "Waiting for Home Assistant on port $PORT (first start can take minutes)..."
  for _ in $(seq 1 120); do
    if curl -fs -o /dev/null "http://localhost:$PORT/"; then
      echo "Ready: http://localhost:$PORT"
      return 0
    fi
    sleep 5
  done
  echo "Not ready yet; check: scripts/dev-ha.sh logs" >&2
}

cmd_up() {
  mkdir -p "$CONFIG_DIR"
  if docker ps -a --format '{{.Names}}' | grep -qx "$NAME"; then
    docker start "$NAME" >/dev/null
  else
    docker run -d --name "$NAME" \
      -e "TZ=$TZ_VALUE" \
      -v "$CONFIG_DIR:/config" \
      -p "$PORT:8123" \
      "$IMAGE" >/dev/null
  fi
  wait_ready
}

cmd_snapshot() {
  docker stop "$NAME" >/dev/null
  wipe "$SNAPSHOT_DIR"
  mkdir -p "$SNAPSHOT_DIR"
  copy_dir "$CONFIG_DIR" "$SNAPSHOT_DIR"
  docker start "$NAME" >/dev/null
  echo "Snapshot saved in .dev/config.snapshot"
}

cmd_reset() {
  remove_container
  wipe "$CONFIG_DIR"
  mkdir -p "$CONFIG_DIR"
  if [ -d "$SNAPSHOT_DIR" ]; then
    copy_dir "$SNAPSHOT_DIR" "$CONFIG_DIR"
    echo "Restored snapshot"
  fi
  cmd_up
}

cmd_destroy() {
  remove_container
  wipe "$CONFIG_DIR"
  wipe "$SNAPSHOT_DIR"
  rmdir "$DEV_DIR" 2>/dev/null || true
  echo "Removed container and .dev/"
}

require_docker
case "${1:-}" in
  up) cmd_up ;;
  snapshot) cmd_snapshot ;;
  reset) cmd_reset ;;
  logs) docker logs -f "$NAME" ;;
  down) remove_container ;;
  destroy) cmd_destroy ;;
  *) usage; exit 1 ;;
esac
