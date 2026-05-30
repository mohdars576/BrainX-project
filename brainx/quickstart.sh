#!/bin/bash

# BrainX AI - Quick Start Script
# This script helps you get BrainX AI up and running quickly

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                  🧠 BrainX AI - Quick Start                    ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check Node.js
echo "✓ Checking Node.js..."
if ! command -v node &> /dev/null; then
    echo "✗ Node.js is not installed. Please install from https://nodejs.org/"
    exit 1
fi
node_version=$(node -v)
echo "  Found: $node_version"

# Check npm
echo "✓ Checking npm..."
if ! command -v npm &> /dev/null; then
    echo "✗ npm is not installed."
    exit 1
fi
npm_version=$(npm -v)
echo "  Found: $npm_version"

echo ""
echo "📦 Your project is ready!"
echo ""
echo "═════════════════════════════════════════════════════════════════"
echo "                      GETTING STARTED"
echo "═════════════════════════════════════════════════════════════════"
echo ""
echo "1️⃣  START FRONTEND (in terminal 1):"
echo "   npm run dev"
echo ""
echo "   ➜ Frontend: http://localhost:3000"
echo ""
echo "2️⃣  START BACKEND (in terminal 2):"
echo ""
echo "   Option A - Python:"
echo "   python backend_example.py"
echo ""
echo "   Option B - Node.js:"
echo "   npm install express cors body-parser"
echo "   node backend_example.js"
echo ""
echo "   ➜ Backend: http://localhost:8000"
echo ""
echo "3️⃣  TEST THE APP:"
echo "   ✓ Go to http://localhost:3000"
echo "   ✓ Enter your name"
echo "   ✓ Start chatting with BrainX AI! 🚀"
echo ""
echo "═════════════════════════════════════════════════════════════════"
echo ""
echo "📝 CONFIGURATION:"
echo "   Edit .env to change backend URL"
echo ""
echo "📚 DOCUMENTATION:"
echo "   - README.md: Features and API documentation"
echo "   - SETUP.md: Detailed setup and troubleshooting"
echo ""
echo "🔗 QUICK LINKS:"
echo "   - Frontend: http://localhost:3000"
echo "   - Backend API: http://localhost:8000"
echo "   - Health Check: http://localhost:8000/health"
echo ""
echo "═════════════════════════════════════════════════════════════════"
echo ""
echo "✨ Happy coding! BrainX AI awaits... 🧠✨"
echo ""
