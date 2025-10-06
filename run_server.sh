#!/bin/bash
# Simple script to run the DRIVA Chatbot API server

echo "Starting DRIVA Chatbot API on Linux server..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run start.sh first to set up the environment."
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found!"
    echo "Using default configuration from env.example"
fi

# Start the application
echo "Starting FastAPI server on http://0.0.0.0:8000"
echo "Press CTRL+C to stop the server"
echo ""
uvicorn main:app --host 0.0.0.0 --port 8000

