#!/usr/bin/env bash
# Distributed RF-OSINT: Pull compact sweep logs over Tailscale SSH
# Repo: https://github.com/J-Messina-OSINT/distributed-rf-osint

set -euo pipefail

# --- Configuration ---
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV_FILE="${ENV_FILE:-${SCRIPT_DIR}/nodes.env}"
REMOTE_DIR="${REMOTE_DIR:-/var/lib/rf-osint/sweeps}"
LOCAL_BASE="${LOCAL_BASE:-${SCRIPT_DIR}/../artifacts}"
SSH_KEY="${SSH_KEY:-}"                      # Optional path, e.g. ~/.ssh/id_ed25519_rf
DELETE_REMOTE="${DELETE_REMOTE:-false}"     # Set true to remove remote files after sync

# Placeholder nodes (override privately in scripts/nodes.env, which is gitignored)
# Format: "node_label|ssh_user|tailscale_ip"
NODES=(
  "node-alpha|pi|100.64.0.10"
  "node-beta|pi|100.64.0.11"
  "node-mobile|pi|100.64.0.12"
)

if [ -f "$ENV_FILE" ]; then
  # shellcheck source=/dev/null
  source "$ENV_FILE"
fi

# --- Preflight Checks ---
for cmd in ssh rsync; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "[ERROR] Required command not found: ${cmd}" >&2
    exit 1
  fi
done

SSH_OPTS=(
  -o BatchMode=yes
  -o ConnectTimeout=10
  -o IdentitiesOnly=yes
  -o StrictHostKeyChecking=accept-new
)
if [ -n "$SSH_KEY" ]; then
  SSH_OPTS+=(-i "$SSH_KEY")
fi

RSYNC_OPTS=(
  -az
  --timeout=20
  --exclude='.*'
  --exclude='*.tmp'
  --include='*.csv'
  --include='*.json'
  --exclude='*'
)
if [ "$DELETE_REMOTE" = "true" ]; then
  RSYNC_OPTS+=(--remove-source-files)
fi

# --- Pull From Each Node ---
for entry in "${NODES[@]}"; do
  IFS='|' read -r NODE_NAME SSH_USER TS_IP <<< "$entry"
  DEST_DIR="${LOCAL_BASE}/${NODE_NAME}"
  mkdir -p "$DEST_DIR"

  echo "[INFO] Syncing ${NODE_NAME} (${TS_IP})..."
  if rsync "${RSYNC_OPTS[@]}" \
    -e "ssh ${SSH_OPTS[*]}" \
    "${SSH_USER}@${TS_IP}:${REMOTE_DIR}/" \
    "${DEST_DIR}/"; then
    echo "[OK] Synced ${NODE_NAME} -> ${DEST_DIR}"
  else
    echo "[WARN] Could not reach ${NODE_NAME} (${TS_IP}). Skipping." >&2
  fi
done
