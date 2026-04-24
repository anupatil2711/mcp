#!/bin/bash
# MCPDischarge — Virtual Environment Setup Script

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv"

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   MCPDischarge — Virtual Environment Setup                 ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment at: $VENV_DIR"
python3 -m venv "$VENV_DIR"

# Activate virtual environment
echo "✅ Virtual environment created"
echo ""
echo "🔧 Installing dependencies..."

# Install requirements
"$VENV_DIR/bin/pip" install --upgrade pip setuptools wheel > /dev/null 2>&1

# Core dependencies
"$VENV_DIR/bin/pip" install \
  fastmcp>=0.1.0 \
  mcp>=1.0.0 \
  numpy>=1.26.0 \
  pandas>=2.1.0 \
  matplotlib>=3.8.0 \
  jsonschema>=4.20.0 \
  langchain>=0.2.0 \
  langchain-openai>=0.1.0 \
  python-dotenv>=1.0.0 \
  rich>=13.7.0 \
  streamlit>=1.28.0 \
  streamlit-elements>=0.1.0 \
  > /dev/null 2>&1

echo "✅ Dependencies installed"
echo ""
echo "════════════════════════════════════════════════════════════"
echo ""
echo "🎉 Setup complete!"
echo ""
echo "📝 To activate the virtual environment, run:"
echo "   source venv/bin/activate"
echo ""
echo "🚀 Then start the UI with:"
echo "   streamlit run ui/app.py"
echo ""
echo "════════════════════════════════════════════════════════════"
