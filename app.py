#!/usr/bin/env python3
"""
eCampus Content Recorder - Simple GUI
Just press Start and navigate through your course!
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import subprocess
import os
import json
import time
from datetime import datetime
from pathlib import Path

class ECampusRecorderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("eCampus Content Recorder")
        self.root.geometry("500x600")
        self.root.configure(bg='#1a1a2e')

        # State
        self.recording = False
        self.browser_process = None
        self.record_thread = None
        self.captured_content = []
        self.capture_count = 0

        # Directories
        self.base_dir = Path(__file__).parent
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = self.base_dir / "extracted_content" / self.session_id

        # Create UI
        self.create_ui()

    def create_ui(self):
        # Title
        title = tk.Label(
            self.root,
            text="📚 eCampus Recorder",
            font=("Helvetica", 24, "bold"),
            fg="#00d9ff",
            bg="#1a1a2e"
        )
        title.pack(pady=20)

        # Subtitle
        subtitle = tk.Label(
            self.root,
            text="Record SCORM course content as you browse",
            font=("Helvetica", 11),
            fg="#888",
            bg="#1a1a2e"
        )
        subtitle.pack()

        # Main button frame
        btn_frame = tk.Frame(self.root, bg="#1a1a2e")
        btn_frame.pack(pady=30)

        # BIG START BUTTON
        self.start_btn = tk.Button(
            btn_frame,
            text="▶  START",
            font=("Helvetica", 20, "bold"),
            fg="white",
            bg="#4CAF50",
            activebackground="#45a049",
            activeforeground="white",
            width=15,
            height=2,
            cursor="hand2",
            relief=tk.FLAT,
            command=self.toggle_recording
        )
        self.start_btn.pack(pady=10)

        # Status indicator
        self.status_frame = tk.Frame(self.root, bg="#1a1a2e")
        self.status_frame.pack(pady=10)

        self.status_dot = tk.Label(
            self.status_frame,
            text="●",
            font=("Helvetica", 16),
            fg="#666",
            bg="#1a1a2e"
        )
        self.status_dot.pack(side=tk.LEFT)

        self.status_label = tk.Label(
            self.status_frame,
            text="Ready - Press Start",
            font=("Helvetica", 12),
            fg="#888",
            bg="#1a1a2e"
        )
        self.status_label.pack(side=tk.LEFT, padx=5)

        # Counter
        self.counter_label = tk.Label(
            self.root,
            text="Pages Captured: 0",
            font=("Helvetica", 14),
            fg="#00ff88",
            bg="#1a1a2e"
        )
        self.counter_label.pack(pady=10)

        # Log area
        log_frame = tk.Frame(self.root, bg="#1a1a2e")
        log_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)

        log_label = tk.Label(
            log_frame,
            text="Activity Log:",
            font=("Helvetica", 10),
            fg="#666",
            bg="#1a1a2e",
            anchor="w"
        )
        log_label.pack(fill=tk.X)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=10,
            font=("Courier", 9),
            bg="#0d1117",
            fg="#00ff88",
            insertbackground="#00ff88"
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=5)

        # Bottom buttons
        bottom_frame = tk.Frame(self.root, bg="#1a1a2e")
        bottom_frame.pack(pady=15)

        self.save_btn = tk.Button(
            bottom_frame,
            text="💾 Save Content",
            font=("Helvetica", 11),
            fg="white",
            bg="#FF9800",
            activebackground="#f57c00",
            width=14,
            cursor="hand2",
            relief=tk.FLAT,
            command=self.save_content
        )
        self.save_btn.pack(side=tk.LEFT, padx=5)

        self.open_folder_btn = tk.Button(
            bottom_frame,
            text="📁 Open Folder",
            font=("Helvetica", 11),
            fg="white",
            bg="#2196F3",
            activebackground="#1976d2",
            width=14,
            cursor="hand2",
            relief=tk.FLAT,
            command=self.open_folder
        )
        self.open_folder_btn.pack(side=tk.LEFT, padx=5)

        # Instructions
        instructions = tk.Label(
            self.root,
            text="Press Start → Browser opens → Navigate course → Content auto-captures",
            font=("Helvetica", 9),
            fg="#555",
            bg="#1a1a2e"
        )
        instructions.pack(pady=10)

    def log(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)

    def update_status(self, text, color="#888"):
        """Update status display"""
        self.status_label.config(text=text)
        self.status_dot.config(fg=color)

    def toggle_recording(self):
        """Toggle recording on/off"""
        if not self.recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        """Start the recording process"""
        self.recording = True
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = self.base_dir / "extracted_content" / self.session_id
        self.session_dir.mkdir(parents=True, exist_ok=True)
        self.captured_content = []
        self.capture_count = 0

        # Update UI
        self.start_btn.config(text="⏹  STOP", bg="#f44336")
        self.update_status("Recording...", "#ff0000")
        self.log("Recording started!")
        self.log(f"Session: {self.session_id}")

        # Start blinking status
        self.blink_status()

        # Open browser with eCampus
        self.log("Opening browser...")
        self.open_browser()

        # Start the screenshot/capture thread
        self.record_thread = threading.Thread(target=self.recording_loop, daemon=True)
        self.record_thread.start()

    def stop_recording(self):
        """Stop recording"""
        self.recording = False
        self.start_btn.config(text="▶  START", bg="#4CAF50")
        self.update_status("Stopped", "#666")
        self.log("Recording stopped!")
        self.log(f"Total captures: {self.capture_count}")

        # Auto-save
        self.save_content()

    def blink_status(self):
        """Blink the status dot while recording"""
        if self.recording:
            current = self.status_dot.cget("fg")
            new_color = "#ff0000" if current == "#660000" else "#660000"
            self.status_dot.config(fg=new_color)
            self.root.after(500, self.blink_status)

    def open_browser(self):
        """Open browser with eCampus"""
        # Create a simple HTML page with auto-injected recorder
        inject_html = self.base_dir / "inject.html"
        with open(inject_html, 'w') as f:
            f.write('''<!DOCTYPE html>
<html>
<head>
    <title>eCampus Recorder - Starting...</title>
    <style>
        body {
            font-family: Arial;
            background: #1a1a2e;
            color: white;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
        }
        .container { text-align: center; }
        h1 { color: #00d9ff; }
        a {
            display: inline-block;
            background: #4CAF50;
            color: white;
            padding: 20px 40px;
            text-decoration: none;
            border-radius: 10px;
            font-size: 18px;
            margin: 20px;
        }
        a:hover { background: #45a049; }
        .note { opacity: 0.7; margin-top: 30px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📚 eCampus Recorder</h1>
        <p>Click the button below to open eCampus:</p>
        <a href="https://ecampus.npcj.edu.jm/login/index.php" target="_blank">Open eCampus Login</a>
        <p class="note">
            After logging in:<br>
            1. Navigate to your SCORM course<br>
            2. The recorder will capture screenshots automatically<br>
            3. Click STOP in the recorder app when done
        </p>
    </div>
</body>
</html>''')

        # Open the browser
        try:
            subprocess.Popen(['xdg-open', str(inject_html)],
                           stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
        except:
            try:
                subprocess.Popen(['firefox', str(inject_html)],
                               stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)
            except:
                subprocess.Popen(['google-chrome', str(inject_html)],
                               stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL)

    def recording_loop(self):
        """Background thread that captures screenshots"""
        screenshot_dir = self.session_dir / "screenshots"
        screenshot_dir.mkdir(exist_ok=True)

        # Wait a bit for browser to open
        time.sleep(3)

        while self.recording:
            try:
                self.capture_count += 1
                filename = screenshot_dir / f"capture_{self.capture_count:04d}.png"

                # Take screenshot using available tool
                result = None
                for cmd in [
                    ['gnome-screenshot', '-f', str(filename)],
                    ['scrot', str(filename)],
                    ['import', '-window', 'root', str(filename)]
                ]:
                    try:
                        result = subprocess.run(cmd, capture_output=True, timeout=5)
                        if result.returncode == 0:
                            break
                    except:
                        continue

                if filename.exists():
                    self.root.after(0, lambda: self.log(f"Captured: capture_{self.capture_count:04d}.png"))
                    self.root.after(0, lambda c=self.capture_count:
                                   self.counter_label.config(text=f"Pages Captured: {c}"))

                    # Store metadata
                    self.captured_content.append({
                        'capture_number': self.capture_count,
                        'timestamp': datetime.now().isoformat(),
                        'filename': f"capture_{self.capture_count:04d}.png"
                    })

            except Exception as e:
                self.root.after(0, lambda: self.log(f"Error: {str(e)}"))

            # Wait before next capture
            time.sleep(5)

    def save_content(self):
        """Save all captured content"""
        if not self.captured_content:
            self.log("Nothing to save yet!")
            return

        try:
            # Save metadata JSON
            json_file = self.session_dir / "captures.json"
            with open(json_file, 'w') as f:
                json.dump({
                    'session_id': self.session_id,
                    'total_captures': self.capture_count,
                    'captures': self.captured_content
                }, f, indent=2)

            # Create summary
            summary_file = self.session_dir / "SUMMARY.txt"
            with open(summary_file, 'w') as f:
                f.write(f"eCampus Recording Session\n")
                f.write(f"{'='*50}\n\n")
                f.write(f"Session ID: {self.session_id}\n")
                f.write(f"Total Screenshots: {self.capture_count}\n")
                f.write(f"Saved to: {self.session_dir}\n\n")
                f.write(f"Screenshots are in the 'screenshots' folder.\n")

            self.log(f"Saved to: {self.session_dir}")
            messagebox.showinfo("Saved!", f"Content saved to:\n{self.session_dir}")

        except Exception as e:
            self.log(f"Save error: {str(e)}")
            messagebox.showerror("Error", f"Could not save: {str(e)}")

    def open_folder(self):
        """Open the output folder"""
        folder = self.session_dir if self.session_dir.exists() else self.base_dir / "extracted_content"
        folder.mkdir(parents=True, exist_ok=True)

        try:
            subprocess.Popen(['xdg-open', str(folder)])
        except:
            self.log(f"Folder: {folder}")


def main():
    root = tk.Tk()

    # Center window
    root.update_idletasks()
    width = 500
    height = 600
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")

    app = ECampusRecorderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
