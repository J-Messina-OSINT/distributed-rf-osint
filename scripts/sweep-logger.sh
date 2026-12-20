#!/usr/bin/env bash
# Distributed RF-OSINT: Scheduled rtl_power sweep logger with SD-card protection
# Repo: https://github.com/J-Messina-OSINT/distributed-rf-osint

set -euo pipefail

# --- Configuration (override via environment or systemd EnvironmentFile) ---
NODE_ID="${NODE_ID:-$(hostname -s)}"
DEVICE_INDEX="${DEVICE_INDEX:-0}"
FREQ_RANGE="${FREQ_RANGE:-144M:148M:10k}"   # start:stop:bin_size
INTEGRATION="${INTEGRATION:-30s}"           # averaging interval per row
DURATION="${DURATION:-15m}"                 # total sweep window per run
GAIN="${GAIN:-35}"                          # manual RF gain (dB)
OUT_DIR="${OUT_DIR:-/var/lib/rf-osint/sweeps}"
RETENTION_DAYS="${RETENTION_DAYS:-7}"
MAX_DISK_PERCENT="${MAX_DISK_PERCENT:-85}"  # abort if filesystem exceeds this %

# --- Preflight Checks ---
if ! command -v rtl_power >/dev/null 2>&1; then
  echo "[ERROR] rtl_power not found. Install rtl-sdr package first." >&2
  exit 1
fi

mkdir -p "$OUT_DIR"

DISK_USED="$(df -P "$OUT_DIR" | awk 'NR==2 {gsub(/%/, "", $5); print $5}')"
if [ "$DISK_USED" -ge "$MAX_DISK_PERCENT" ]; then
  echo "[WARN] Disk usage at ${DISK_USED}% (limit: ${MAX_DISK_PERCENT}%). Pruning and aborting sweep." >&2
  find "$OUT_DIR" -type f -name '*.csv' -mtime +"$RETENTION_DAYS" -delete
  exit 0
fi

# --- Atomic Sweep Execution ---
TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"
BASE_NAME="${NODE_ID}_${TIMESTAMP}"
TMP_FILE="${OUT_DIR}/.${BASE_NAME}.tmp"
FINAL_FILE="${OUT_DIR}/${BASE_NAME}.csv"

cleanup() {
  rm -f "$TMP_FILE"
}
trap cleanup EXIT

echo "[INFO] Starting sweep on ${NODE_ID} (${FREQ_RANGE}, ${DURATION}, gain=${GAIN})..."
TZ=UTC rtl_power \
  -d "$DEVICE_INDEX" \
  -f "$FREQ_RANGE" \
  -i "$INTEGRATION" \
  -e "$DURATION" \
  -g "$GAIN" \
  "$TMP_FILE"

mv "$TMP_FILE" "$FINAL_FILE"
echo "[INFO] Saved sweep to ${FINAL_FILE}"

# --- Rolling Log Retention ---
find "$OUT_DIR" -type f -name '*.csv' -mtime +"$RETENTION_DAYS" -delete
