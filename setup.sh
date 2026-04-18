#!/bin/bash
# setup.sh — One-command setup for Panchang Website

echo "🕉  Setting up Panchang Website..."

# Check Python
if ! command -v python3 &>/dev/null; then
  echo "❌ Python 3 is required. Please install it first."
  exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install pyswisseph Flask --break-system-packages 2>/dev/null || pip3 install pyswisseph Flask

echo ""
echo "✅ Setup complete!"
echo ""
echo "▶  Run the app:    python3 app.py"
echo "🌐 Open browser:   http://127.0.0.1:5000"
echo ""
