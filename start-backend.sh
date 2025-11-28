#!/bin/bash

# Start HoverAI Backend Server

cd "$(dirname "$0")/backend"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
if [ ! -f "venv/.installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch venv/.installed
fi

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "Warning: Ollama doesn't seem to be running on localhost:11434"
    echo "Please start Ollama first: ollama serve"
    echo ""
fi

echo "Starting HoverAI Backend on http://localhost:3000"
echo "Press Ctrl+C to stop"
echo ""

python app.py

