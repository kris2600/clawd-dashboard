#!/bin/bash
# Knowledge Hub Launcher

echo "📚 OpenClaw Knowledge Hub"
echo "========================"
echo ""

# Check if in correct directory
if [ ! -f "src/enhanced.py" ]; then
    echo "❌ Please run from knowledge-hub directory"
    exit 1
fi

# Menu
echo "Choose an option:"
echo ""
echo "1. 🚀 Quick Start (init + index)"
echo "2. 🔍 Search Skills"
echo "3. 📊 View Statistics"
echo "4. 📂 Browse by Category"
echo "5. 🎯 Get Recommendations"
echo "6. ⭐ Show Popular Skills"
echo "7. 🌐 Launch Web Interface"
echo "8. 📤 Export to JSON"
echo ""
read -p "Enter choice (1-8): " choice

case $choice in
    1)
        echo ""
        python3 src/enhanced.py init
        python3 src/enhanced.py index
        echo ""
        echo "✅ Knowledge Hub is ready!"
        echo "Run './hub.sh' again to search or browse"
        ;;
    2)
        echo ""
        read -p "Enter search query: " query
        python3 src/enhanced.py search "$query"
        ;;
    3)
        echo ""
        python3 src/enhanced.py stats
        ;;
    4)
        echo ""
        python3 src/enhanced.py categories
        ;;
    5)
        echo ""
        read -p "What do you want to do? " need
        python3 src/recommender.py recommend "$need"
        ;;
    6)
        echo ""
        python3 src/recommender.py popular
        ;;
    7)
        echo ""
        echo "🌐 Launching web interface..."
        echo "Open http://localhost:8501 in your browser"
        echo ""
        streamlit run src/web_app.py
        ;;
    8)
        echo ""
        python3 src/enhanced.py export
        ;;
    *)
        echo "Invalid choice"
        ;;
esac
