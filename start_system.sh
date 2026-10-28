#!/usr/bin/env bash

BASE_DIR="/home/han/GitHub/earthquake-dissemination"
cd "$BASE_DIR" || exit 1

echo "[*] Starting Decoupled Earthquake Automation System..."

# 1. Launch Telethon Listener in background
python3 telethon_listener.py > telethon_listener.log 2>&1 &
TELETHON_PID=$!
echo "[+] Telethon Listener started with PID: $TELETHON_PID"

# 2. Launch Queue Manager in background
python3 queue_manager.py > queue_manager.log 2>&1 &
QUEUE_PID=$!
echo "[+] Queue Manager started with PID: $QUEUE_PID"

echo "=========================================================================="
echo "System active. Logs written to telethon_listener.log and queue_manager.log"
echo "To stop both processes, run: kill $TELETHON_PID $QUEUE_PID"
echo "=========================================================================="