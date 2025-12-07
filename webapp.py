#!/usr/bin/env python3
"""
eCampus Content Recorder - Web UI
Simple web interface - just press Start!
"""

import http.server
import socketserver
import threading
import subprocess
import os
import json
import time
import webbrowser
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qs

# Configuration
PORT = 8888
BASE_DIR = Path(__file__).parent
SCREENSHOTS_DIR = BASE_DIR / "extracted_content"

# Global state
recording = False
capture_count = 0
session_id = None
session_dir = None
record_thread = None

HTML_PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>eCampus Recorder</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: white;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        .container {
            text-align: center;
            padding: 40px;
            max-width: 500px;
        }
        h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            background: linear-gradient(45deg, #00d9ff, #00ff88);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        .subtitle {
            opacity: 0.7;
            margin-bottom: 40px;
        }
        #startBtn {
            width: 200px;
            height: 200px;
            border-radius: 50%;
            border: none;
            background: linear-gradient(145deg, #4CAF50, #45a049);
            color: white;
            font-size: 28px;
            font-weight: bold;
            cursor: pointer;
            box-shadow: 0 10px 40px rgba(76, 175, 80, 0.4);
            transition: all 0.3s ease;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            margin: 0 auto;
        }
        #startBtn:hover {
            transform: scale(1.05);
            box-shadow: 0 15px 50px rgba(76, 175, 80, 0.5);
        }
        #startBtn.recording {
            background: linear-gradient(145deg, #f44336, #d32f2f);
            box-shadow: 0 10px 40px rgba(244, 67, 54, 0.4);
            animation: pulse 1.5s infinite;
        }
        #startBtn .icon {
            font-size: 50px;
            margin-bottom: 10px;
        }
        @keyframes pulse {
            0% { box-shadow: 0 10px 40px rgba(244, 67, 54, 0.4); }
            50% { box-shadow: 0 10px 60px rgba(244, 67, 54, 0.7); }
            100% { box-shadow: 0 10px 40px rgba(244, 67, 54, 0.4); }
        }
        .status {
            margin-top: 30px;
            padding: 20px;
            background: rgba(255,255,255,0.1);
            border-radius: 15px;
        }
        .status-dot {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #666;
            margin-right: 10px;
        }
        .status-dot.active {
            background: #ff0000;
            animation: blink 1s infinite;
        }
        @keyframes blink {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }
        #counter {
            font-size: 2em;
            color: #00ff88;
            margin: 20px 0;
        }
        #log {
            margin-top: 20px;
            background: #0d1117;
            border-radius: 10px;
            padding: 15px;
            text-align: left;
            font-family: monospace;
            font-size: 12px;
            max-height: 150px;
            overflow-y: auto;
            color: #00ff88;
        }
        .buttons {
            margin-top: 20px;
            display: flex;
            gap: 10px;
            justify-content: center;
        }
        .btn {
            padding: 12px 25px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            transition: all 0.2s;
        }
        .btn-save { background: #FF9800; color: white; }
        .btn-folder { background: #2196F3; color: white; }
        .btn-ecampus { background: #9C27B0; color: white; }
        .btn:hover { transform: translateY(-2px); opacity: 0.9; }
        .instructions {
            margin-top: 30px;
            padding: 15px;
            background: rgba(0,217,255,0.1);
            border-radius: 10px;
            font-size: 13px;
            line-height: 1.6;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📚 eCampus Recorder</h1>
        <p class="subtitle">Press the button to start recording</p>

        <button id="startBtn" onclick="toggleRecording()">
            <span class="icon">▶</span>
            <span id="btnText">START</span>
        </button>

        <div class="status">
            <span class="status-dot" id="statusDot"></span>
            <span id="statusText">Ready - Press Start</span>
            <div id="counter">Captures: 0</div>
        </div>

        <div id="log"></div>

        <div class="buttons">
            <button class="btn btn-ecampus" onclick="openEcampus()">🌐 Open eCampus</button>
            <button class="btn btn-save" onclick="saveContent()">💾 Save</button>
            <button class="btn btn-folder" onclick="openFolder()">📁 Folder</button>
        </div>

        <div class="instructions">
            <strong>How to use:</strong><br>
            1. Click START → Opens eCampus<br>
            2. Log in and navigate to your course<br>
            3. Screenshots are captured every 5 seconds<br>
            4. Click STOP when done
        </div>
    </div>

    <script>
        let isRecording = false;

        function log(msg) {
            const logDiv = document.getElementById('log');
            const time = new Date().toLocaleTimeString();
            logDiv.innerHTML += `[${time}] ${msg}<br>`;
            logDiv.scrollTop = logDiv.scrollHeight;
        }

        function toggleRecording() {
            const btn = document.getElementById('startBtn');
            const btnText = document.getElementById('btnText');
            const icon = btn.querySelector('.icon');
            const statusDot = document.getElementById('statusDot');
            const statusText = document.getElementById('statusText');

            if (!isRecording) {
                // Start recording
                fetch('/start').then(r => r.json()).then(data => {
                    if (data.status === 'started') {
                        isRecording = true;
                        btn.classList.add('recording');
                        icon.textContent = '⏹';
                        btnText.textContent = 'STOP';
                        statusDot.classList.add('active');
                        statusText.textContent = 'Recording...';
                        log('Recording started!');
                        log('Navigate through your course...');

                        // Start polling for updates
                        pollStatus();
                    }
                });
            } else {
                // Stop recording
                fetch('/stop').then(r => r.json()).then(data => {
                    isRecording = false;
                    btn.classList.remove('recording');
                    icon.textContent = '▶';
                    btnText.textContent = 'START';
                    statusDot.classList.remove('active');
                    statusText.textContent = 'Stopped';
                    log('Recording stopped!');
                    log(`Total captures: ${data.count}`);
                });
            }
        }

        function pollStatus() {
            if (!isRecording) return;

            fetch('/status').then(r => r.json()).then(data => {
                document.getElementById('counter').textContent = `Captures: ${data.count}`;
                if (isRecording) {
                    setTimeout(pollStatus, 2000);
                }
            });
        }

        function openEcampus() {
            window.open('https://ecampus.npcj.edu.jm', '_blank');
            log('Opened eCampus in new tab');
        }

        function saveContent() {
            fetch('/save').then(r => r.json()).then(data => {
                log(`Saved to: ${data.folder}`);
                alert('Content saved!');
            });
        }

        function openFolder() {
            fetch('/folder').then(r => r.json()).then(data => {
                log(`Opening folder: ${data.folder}`);
            });
        }

        log('Ready! Press START to begin.');
    </script>
</body>
</html>
'''

class RecorderHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        global recording, capture_count, session_id, session_dir

        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode())

        elif self.path == '/start':
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            session_dir = SCREENSHOTS_DIR / session_id / "screenshots"
            session_dir.mkdir(parents=True, exist_ok=True)
            recording = True
            capture_count = 0

            # Start capture thread
            thread = threading.Thread(target=capture_loop, daemon=True)
            thread.start()

            # Open eCampus
            webbrowser.open('https://ecampus.npcj.edu.jm')

            self.send_json({'status': 'started', 'session': session_id})

        elif self.path == '/stop':
            recording = False
            self.send_json({'status': 'stopped', 'count': capture_count})

        elif self.path == '/status':
            self.send_json({'recording': recording, 'count': capture_count})

        elif self.path == '/save':
            save_session()
            folder = str(session_dir.parent) if session_dir else str(SCREENSHOTS_DIR)
            self.send_json({'status': 'saved', 'folder': folder})

        elif self.path == '/folder':
            folder = str(session_dir.parent) if session_dir else str(SCREENSHOTS_DIR)
            subprocess.Popen(['xdg-open', folder], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.send_json({'status': 'opened', 'folder': folder})

        else:
            self.send_response(404)
            self.end_headers()

    def send_json(self, data):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, format, *args):
        pass  # Suppress HTTP logs


def capture_loop():
    """Background thread that captures screenshots"""
    global capture_count, recording

    time.sleep(3)  # Wait for browser to open

    while recording:
        try:
            capture_count += 1
            filename = session_dir / f"capture_{capture_count:04d}.png"

            # Try different screenshot tools
            for cmd in [
                ['gnome-screenshot', '-f', str(filename)],
                ['scrot', str(filename)],
                ['import', '-window', 'root', str(filename)]
            ]:
                try:
                    result = subprocess.run(cmd, capture_output=True, timeout=5)
                    if result.returncode == 0 and filename.exists():
                        break
                except:
                    continue

        except Exception as e:
            print(f"Capture error: {e}")

        time.sleep(5)


def save_session():
    """Save session data"""
    if not session_dir:
        return

    summary_file = session_dir.parent / "SUMMARY.txt"
    with open(summary_file, 'w') as f:
        f.write(f"eCampus Recording Session\n")
        f.write(f"{'='*50}\n\n")
        f.write(f"Session ID: {session_id}\n")
        f.write(f"Total Screenshots: {capture_count}\n")
        f.write(f"Folder: {session_dir}\n")


def main():
    global recording

    print("╔══════════════════════════════════════════════════════════════╗")
    print("║           eCampus Content Recorder                           ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print()
    print(f"Starting server at http://localhost:{PORT}")
    print("Opening browser...")
    print()
    print("Press Ctrl+C to quit")
    print()

    # Start server in a thread
    with socketserver.TCPServer(("", PORT), RecorderHandler) as httpd:
        # Open browser
        webbrowser.open(f'http://localhost:{PORT}')

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down...")
            recording = False


if __name__ == "__main__":
    main()
