#!/bin/bash
# Quick Start Guide for MCPDischarge UI

echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║   MCPDischarge — Virtual Environment & UI Quick Start Guide       ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$PROJECT_DIR/venv"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}📁 Project Directory:${NC} $PROJECT_DIR"
echo ""

# ════════════════════════════════════════════════════════════════════════════
# STEP 1: Create Virtual Environment
# ════════════════════════════════════════════════════════════════════════════

if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}Step 1: Creating Python virtual environment...${NC}"
    python3 -m venv "$VENV_DIR"
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${GREEN}✅ Virtual environment already exists${NC}"
fi

echo ""

# ════════════════════════════════════════════════════════════════════════════
# STEP 2: Activate Virtual Environment
# ════════════════════════════════════════════════════════════════════════════

echo -e "${YELLOW}Step 2: Activating virtual environment...${NC}"
source "$VENV_DIR/bin/activate"
echo -e "${GREEN}✅ Virtual environment activated${NC}"
echo -e "   $(python3 --version)"

echo ""

# ════════════════════════════════════════════════════════════════════════════
# STEP 3: Install Dependencies
# ════════════════════════════════════════════════════════════════════════════

echo -e "${YELLOW}Step 3: Installing dependencies...${NC}"

# Upgrade pip
pip install --upgrade pip > /dev/null 2>&1

# Install packages
packages=(
    "fastmcp>=0.1.0"
    "mcp>=1.0.0"
    "numpy>=1.26.0"
    "pandas>=2.1.0"
    "matplotlib>=3.8.0"
    "jsonschema>=4.20.0"
    "langchain>=0.2.0"
    "langchain-openai>=0.1.0"
    "python-dotenv>=1.0.0"
    "rich>=13.7.0"
    "streamlit>=1.28.0"
    "streamlit-elements>=0.1.0"
)

for package in "${packages[@]}"; do
    echo "  Installing $package..."
    pip install "$package" > /dev/null 2>&1
done

echo -e "${GREEN}✅ All dependencies installed${NC}"

echo ""

# ════════════════════════════════════════════════════════════════════════════
# STEP 4: Generate Data (if not already done)
# ════════════════════════════════════════════════════════════════════════════

if [ ! -f "$PROJECT_DIR/data/ehr_patients.json" ]; then
    echo -e "${YELLOW}Step 4: Generating synthetic healthcare data...${NC}"
    cd "$PROJECT_DIR/data"
    python3 generate_dataset.py
    echo -e "${GREEN}✅ Data generated${NC}"
    cd "$PROJECT_DIR"
else
    echo -e "${GREEN}✅ Data already exists (skipped generation)${NC}"
fi

echo ""

# ════════════════════════════════════════════════════════════════════════════
# DONE
# ════════════════════════════════════════════════════════════════════════════

echo "════════════════════════════════════════════════════════════════════"
echo ""
echo -e "${GREEN}🎉 Setup Complete!${NC}"
echo ""
echo -e "${BLUE}📊 To run the UI:${NC}"
echo ""
echo -e "   ${YELLOW}Option 1: Basic UI${NC}"
echo "   streamlit run $PROJECT_DIR/ui/app.py"
echo ""
echo -e "   ${YELLOW}Option 2: Advanced UI (with LangGraph visualization)${NC}"
echo "   streamlit run $PROJECT_DIR/ui/app_advanced.py"
echo ""
echo -e "${BLUE}🧪 To run tests directly:${NC}"
echo "   python3 $PROJECT_DIR/src/agents/discharge_agent.py PAT-001"
echo "   python3 $PROJECT_DIR/demo/demo.py"
echo "   python3 $PROJECT_DIR/evaluation/eval_report.py"
echo ""
echo -e "${BLUE}📚 Documentation:${NC}"
echo "   README.md — Project overview"
echo "   IMPLEMENTATION.md — Complete implementation guide"
echo "   PROJECT_SUMMARY.md — Summary of all components"
echo ""
echo "════════════════════════════════════════════════════════════════════"
echo ""
