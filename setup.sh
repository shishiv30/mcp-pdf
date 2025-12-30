#!/bin/bash
# Setup script for MCP PDF service

echo "🚀 Setting up MCP PDF Service..."

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
fi

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your API keys and configuration"
echo "2. Start OpenSearch (e.g., using Docker)"
echo "3. Run: python init_database.py /path/to/your/document.pdf"
echo "4. Run MCP server: python main.py"
echo "5. Or start Web UI: python web_ui.py"

