#!/bin/bash

# Discord Verification Bot - Startup Script

echo ""
echo "========================================"
echo "Discord Verification Bot - Startup"
echo "========================================"
echo ""

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "ERROR: .env file not found!"
    echo "Please copy .env.example to .env and fill in your credentials."
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Virtual environment not found. Running setup..."
    chmod +x setup.sh
    ./setup.sh
    source venv/bin/activate
fi

echo ""
echo "========================================"
echo "Starting Discord Verification Bot..."
echo "========================================"
echo ""
echo "1. Discord Bot (bot.py)"
echo "2. Web Dashboard (dashboard/app.py)"
echo ""

# Start the bot in the background
python bot.py &
BOT_PID=$!
echo "✓ Bot started (PID: $BOT_PID)"

# Wait a moment
sleep 2

# Start the dashboard in the background
cd dashboard
python app.py &
DASHBOARD_PID=$!
echo "✓ Dashboard started (PID: $DASHBOARD_PID)"

echo ""
echo "========================================"
echo "✓ Services Started!"
echo "========================================"
echo ""
echo "Bot: Running in background"
echo "Dashboard: http://localhost:5000"
echo ""
echo "To stop all services, press Ctrl+C"
echo ""

# Wait for user to stop
wait

echo ""
echo "Shutting down..."
kill $BOT_PID 2>/dev/null
kill $DASHBOARD_PID 2>/dev/null
echo "Done!"
