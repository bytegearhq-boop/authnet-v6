#!/bin/bash

# Start the API server in the background
echo "Starting API Server..."
python server.py &

# Start the Telegram Bot in the foreground
echo "Starting Telegram Bot..."
python main.py
