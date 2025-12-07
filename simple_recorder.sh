#!/bin/bash
#
# Simple Screen Recorder for eCampus
# Captures screenshots at intervals while you browse
#

SESSION_DIR="$HOME/ecampus_recorder/screenshots/session_$(date +%Y%m%d_%H%M%S)"
INTERVAL=${1:-5}  # Default 5 seconds
COUNTER=0

# Create session directory
mkdir -p "$SESSION_DIR"

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║           Simple eCampus Screen Recorder                     ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""
echo "Session directory: $SESSION_DIR"
echo "Capture interval: ${INTERVAL} seconds"
echo ""
echo "Instructions:"
echo "  1. Open Firefox/Chrome and navigate to eCampus"
echo "  2. Log in and open the SCORM course"
echo "  3. This script will capture screenshots automatically"
echo "  4. Press Ctrl+C to stop recording"
echo ""
echo "Starting in 3 seconds..."
sleep 3

echo ""
echo "🔴 RECORDING... (Press Ctrl+C to stop)"
echo ""

# Check which screenshot tool is available
if command -v gnome-screenshot &> /dev/null; then
    SCREENSHOT_CMD="gnome-screenshot -f"
elif command -v scrot &> /dev/null; then
    SCREENSHOT_CMD="scrot"
elif command -v import &> /dev/null; then
    SCREENSHOT_CMD="import -window root"
else
    echo "Error: No screenshot tool found!"
    echo "Please install one of: gnome-screenshot, scrot, or imagemagick"
    exit 1
fi

# Trap Ctrl+C
trap "echo ''; echo 'Stopping...'; echo 'Screenshots saved to: $SESSION_DIR'; echo 'Total captures: $COUNTER'; exit 0" SIGINT

# Main recording loop
while true; do
    COUNTER=$((COUNTER + 1))
    FILENAME="$SESSION_DIR/capture_$(printf '%04d' $COUNTER).png"

    # Take screenshot
    if [[ "$SCREENSHOT_CMD" == "gnome-screenshot -f" ]]; then
        gnome-screenshot -f "$FILENAME" 2>/dev/null
    elif [[ "$SCREENSHOT_CMD" == "scrot" ]]; then
        scrot "$FILENAME" 2>/dev/null
    else
        import -window root "$FILENAME" 2>/dev/null
    fi

    # Show progress
    echo "[$(date +%H:%M:%S)] Captured: capture_$(printf '%04d' $COUNTER).png"

    sleep $INTERVAL
done
