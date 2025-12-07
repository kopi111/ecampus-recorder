#!/bin/bash
#
# eCampus Content Recorder - Quick Start
#

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║           eCampus Content Recorder                           ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "Choose a recording method:"
echo ""
echo "  1) Open instructions page (recommended first)"
echo "  2) Run Python automation (requires selenium)"
echo "  3) Run simple screenshot recorder"
echo "  4) Open eCampus in browser"
echo "  5) Exit"
echo ""
read -p "Enter choice [1-5]: " choice

case $choice in
    1)
        echo "Opening instructions..."
        xdg-open "$HOME/ecampus_recorder/index.html" 2>/dev/null || \
        firefox "$HOME/ecampus_recorder/index.html" 2>/dev/null || \
        google-chrome "$HOME/ecampus_recorder/index.html" 2>/dev/null
        ;;
    2)
        echo "Starting Python recorder..."
        python3 "$HOME/ecampus_recorder/recorder.py"
        ;;
    3)
        echo "Starting screenshot recorder..."
        "$HOME/ecampus_recorder/simple_recorder.sh"
        ;;
    4)
        echo "Opening eCampus..."
        xdg-open "https://ecampus.npcj.edu.jm" 2>/dev/null || \
        firefox "https://ecampus.npcj.edu.jm" 2>/dev/null
        ;;
    5)
        echo "Goodbye!"
        exit 0
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac
