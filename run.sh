#!/bin/bash

# Zeitgeist Agent Runner Script
# Activates virtual environment and runs the agent

set -e

echo "🚀 Starting Zeitgeist Agent..."
echo ""

# Check if .venv exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python -m venv .venv"
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "Please create .env from .env.example and configure your API keys."
    echo ""
    read -p "Do you want to run setup_check.py first? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        python setup_check.py
        exit 0
    fi
fi

# Run the agent
python agent.py

echo ""
echo "✅ Agent execution complete!"
echo "Check the output_*.json file for results."
