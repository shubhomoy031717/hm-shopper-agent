#!/bin/bash
# H&M Shopping Agent — launcher
# Usage: ./run.sh

cd "$(dirname "$0")"

# Check for API key
if [ -z "$ANTHROPIC_API_KEY" ] && [ ! -f ".env" ]; then
  echo ""
  echo "⚠️  ANTHROPIC_API_KEY not set."
  echo "    Either:"
  echo "    1. export ANTHROPIC_API_KEY=sk-ant-..."
  echo "    2. Create a .env file:  echo 'ANTHROPIC_API_KEY=sk-ant-...' > .env"
  echo ""
  exit 1
fi

# Create venv if missing
if [ ! -d "venv" ]; then
  echo "Setting up Python environment..."
  python3 -m venv venv
  venv/bin/pip install -q flask python-dotenv anthropic
fi

echo ""
echo "  Starting H&M Shopping Agent..."
echo "  Open http://localhost:5000 in your browser"
echo "  Press Ctrl+C to stop"
echo ""

venv/bin/python3 server.py
