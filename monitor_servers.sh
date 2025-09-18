#!/bin/bash
# Server monitoring script wrapper
# Bu script collect_server_info.py ni ishga tushiradi va loglarni saqlaydi

SCRIPT_DIR="/home/davron/Desktop/dynamic_server"
LOG_DIR="$SCRIPT_DIR/logs"
LOG_FILE="$LOG_DIR/server_monitor_$(date +%Y%m%d).log"

# Create log directory if it doesn't exist
mkdir -p "$LOG_DIR"

# Change to script directory
cd "$SCRIPT_DIR"

# Run the Python script with logging
echo "$(date): Starting server information collection..." >> "$LOG_FILE"
python3 collect_server_info.py >> "$LOG_FILE" 2>&1

if [ $? -eq 0 ]; then
    echo "$(date): Server information collection completed successfully" >> "$LOG_FILE"
else
    echo "$(date): Server information collection failed with exit code $?" >> "$LOG_FILE"
fi

# Keep only last 7 days of logs
find "$LOG_DIR" -name "server_monitor_*.log" -mtime +7 -delete
