#!/bin/bash
# Start script for DRIVA Chatbot API

echo "Starting DRIVA Chatbot API..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found!"
    echo "Please copy env.example to .env and configure your settings."
    echo "Running with default configuration..."
fi

# Start the application
echo "Starting FastAPI server..."
uvicorn main:app --reload --host 0.0.0.0 --port 8000

