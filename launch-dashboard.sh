#!/bin/bash
# Clawd Project Dashboard Launcher

echo "🎯 Clawd Project Dashboard"
echo "=========================="
echo ""

# Check if streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "⚠️  Streamlit not found. Installing..."
    pip3 install streamlit --user
    
    # Add to PATH if needed
    export PATH="$HOME/Library/Python/3.9/bin:$PATH"
fi

# Launch dashboard
echo "🚀 Starting dashboard..."
echo "📱 Open http://localhost:8501 in your browser"
echo ""

cd /Users/kris2600/clawd
streamlit run dashboard.py
