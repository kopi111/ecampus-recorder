#!/usr/bin/env python3
"""
eCampus SCORM Content Recorder
Records and extracts content as you navigate through SCORM courses.
"""

import os
import sys
import time
import json
import signal
import subprocess
from datetime import datetime
from pathlib import Path

# Check and install dependencies
def install_dependencies():
    """Install required packages if missing"""
    packages = ['selenium', 'Pillow', 'pytesseract']
    for pkg in packages:
        try:
            __import__(pkg.lower().replace('-', '_'))
        except ImportError:
            print(f"Installing {pkg}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', pkg, '-q'])

try:
    install_dependencies()
except Exception as e:
    print(f"Warning: Could not install some dependencies: {e}")

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.firefox.options import Options as FirefoxOptions
    from selenium.webdriver.firefox.service import Service as FirefoxService
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("Selenium not available - will use alternative methods")

try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

# Configuration
BASE_DIR = Path(__file__).parent
SCREENSHOTS_DIR = BASE_DIR / "screenshots"
CONTENT_DIR = BASE_DIR / "extracted_content"
LOGS_DIR = BASE_DIR / "logs"

# eCampus credentials
ECAMPUS_URL = "https://ecampus.npcj.edu.jm"
USERNAME = "dwayne.aitken"
PASSWORD = "D@a42214221"

class ContentRecorder:
    def __init__(self):
        self.driver = None
        self.recording = False
        self.content_log = []
        self.screenshot_count = 0
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = CONTENT_DIR / self.session_id
        self.session_dir.mkdir(parents=True, exist_ok=True)

    def setup_browser(self):
        """Setup Firefox browser with Selenium"""
        if not SELENIUM_AVAILABLE:
            print("Selenium not available!")
            return False

        print("Setting up Firefox browser...")
        options = FirefoxOptions()
        # options.add_argument('--headless')  # Commented out so you can see the browser

        try:
            self.driver = webdriver.Firefox(options=options)
            self.driver.set_window_size(1920, 1080)
            print("Browser started successfully!")
            return True
        except Exception as e:
            print(f"Error starting browser: {e}")
            print("Trying with geckodriver...")
            try:
                service = FirefoxService(executable_path='/usr/bin/geckodriver')
                self.driver = webdriver.Firefox(service=service, options=options)
                return True
            except Exception as e2:
                print(f"Error: {e2}")
                return False

    def login(self):
        """Login to eCampus"""
        print(f"Navigating to {ECAMPUS_URL}...")
        self.driver.get(f"{ECAMPUS_URL}/login/index.php")
        time.sleep(2)

        try:
            # Find and fill login form
            username_field = self.driver.find_element(By.ID, "username")
            password_field = self.driver.find_element(By.ID, "password")

            username_field.send_keys(USERNAME)
            password_field.send_keys(PASSWORD)

            # Click login button
            login_btn = self.driver.find_element(By.ID, "loginbtn")
            login_btn.click()

            time.sleep(3)
            print("Login successful!")
            return True
        except Exception as e:
            print(f"Login error: {e}")
            return False

    def navigate_to_scorm(self, scorm_id=2115):
        """Navigate to SCORM content"""
        url = f"{ECAMPUS_URL}/mod/scorm/view.php?id={scorm_id}"
        print(f"Navigating to SCORM: {url}")
        self.driver.get(url)
        time.sleep(2)

        # Try to click Enter button
        try:
            enter_btn = self.driver.find_element(By.ID, "n")
            enter_btn.click()
            print("Entered SCORM player")
            time.sleep(3)
        except:
            print("Could not find Enter button, may already be in player")

    def capture_screenshot(self, name=None):
        """Capture a screenshot"""
        self.screenshot_count += 1
        if name is None:
            name = f"capture_{self.screenshot_count:04d}"

        filename = self.session_dir / f"{name}.png"
        self.driver.save_screenshot(str(filename))
        print(f"Screenshot saved: {filename}")

        # Try OCR if available
        if OCR_AVAILABLE:
            try:
                img = Image.open(filename)
                text = pytesseract.image_to_string(img)
                if text.strip():
                    text_file = self.session_dir / f"{name}.txt"
                    with open(text_file, 'w') as f:
                        f.write(text)
                    print(f"OCR text saved: {text_file}")
                    return text
            except Exception as e:
                print(f"OCR error: {e}")

        return None

    def extract_page_content(self):
        """Extract text content from current page"""
        content = {
            'timestamp': datetime.now().isoformat(),
            'url': self.driver.current_url,
            'title': self.driver.title,
            'text': '',
            'links': [],
            'images': []
        }

        try:
            # Get all text
            body = self.driver.find_element(By.TAG_NAME, "body")
            content['text'] = body.text

            # Get links
            links = self.driver.find_elements(By.TAG_NAME, "a")
            content['links'] = [{'text': l.text, 'href': l.get_attribute('href')}
                               for l in links if l.get_attribute('href')]

            # Get images
            images = self.driver.find_elements(By.TAG_NAME, "img")
            content['images'] = [img.get_attribute('src') for img in images
                                if img.get_attribute('src')]

        except Exception as e:
            print(f"Error extracting content: {e}")

        return content

    def extract_iframe_content(self):
        """Extract content from iframes (SCORM often uses iframes)"""
        iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
        iframe_contents = []

        for i, iframe in enumerate(iframes):
            try:
                self.driver.switch_to.frame(iframe)
                content = self.extract_page_content()
                content['iframe_index'] = i
                iframe_contents.append(content)
                self.driver.switch_to.default_content()
            except Exception as e:
                print(f"Error extracting iframe {i}: {e}")
                self.driver.switch_to.default_content()

        return iframe_contents

    def record_current_state(self):
        """Record the current state of the page"""
        print("\n--- Recording current state ---")

        # Capture screenshot
        screenshot_text = self.capture_screenshot()

        # Extract page content
        page_content = self.extract_page_content()

        # Extract iframe content
        iframe_content = self.extract_iframe_content()

        # Combine all content
        record = {
            'timestamp': datetime.now().isoformat(),
            'screenshot': f"capture_{self.screenshot_count:04d}.png",
            'ocr_text': screenshot_text,
            'page_content': page_content,
            'iframe_content': iframe_content
        }

        self.content_log.append(record)

        # Save to file
        log_file = self.session_dir / "content_log.json"
        with open(log_file, 'w') as f:
            json.dump(self.content_log, f, indent=2)

        print(f"Content recorded! Total records: {len(self.content_log)}")
        return record

    def start_auto_recording(self, interval=5):
        """Start automatic recording at intervals"""
        print(f"\nStarting auto-recording every {interval} seconds...")
        print("Navigate through the course. Press Ctrl+C to stop.\n")

        self.recording = True
        last_url = None

        try:
            while self.recording:
                current_url = self.driver.current_url

                # Record if URL changed or at interval
                if current_url != last_url:
                    print(f"\n[Page changed] {current_url}")
                    self.record_current_state()
                    last_url = current_url

                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n\nRecording stopped by user.")
            self.stop_recording()

    def stop_recording(self):
        """Stop recording and save final report"""
        self.recording = False

        # Generate summary report
        report = {
            'session_id': self.session_id,
            'total_screenshots': self.screenshot_count,
            'total_records': len(self.content_log),
            'pages_visited': list(set(r['page_content']['url'] for r in self.content_log)),
            'session_dir': str(self.session_dir)
        }

        report_file = self.session_dir / "session_report.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)

        # Create text summary
        summary_file = self.session_dir / "SUMMARY.txt"
        with open(summary_file, 'w') as f:
            f.write(f"eCampus Recording Session: {self.session_id}\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Total Screenshots: {self.screenshot_count}\n")
            f.write(f"Total Content Records: {len(self.content_log)}\n")
            f.write(f"\nPages Visited:\n")
            for url in report['pages_visited']:
                f.write(f"  - {url}\n")
            f.write(f"\nAll content saved to: {self.session_dir}\n")

            # Combine all extracted text
            f.write("\n\n" + "=" * 50 + "\n")
            f.write("EXTRACTED TEXT CONTENT\n")
            f.write("=" * 50 + "\n\n")

            for record in self.content_log:
                f.write(f"\n--- {record['timestamp']} ---\n")
                if record['page_content']['text']:
                    f.write(record['page_content']['text'][:2000])
                    f.write("\n")

        print(f"\nSession saved to: {self.session_dir}")
        print(f"Summary: {summary_file}")

    def cleanup(self):
        """Close browser and cleanup"""
        if self.driver:
            self.driver.quit()
            print("Browser closed.")


def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║           eCampus SCORM Content Recorder                     ║
║   Records and extracts content as you navigate the course    ║
╚══════════════════════════════════════════════════════════════╝
    """)

    recorder = ContentRecorder()

    # Handle Ctrl+C gracefully
    def signal_handler(sig, frame):
        print("\n\nShutting down...")
        recorder.stop_recording()
        recorder.cleanup()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    if not SELENIUM_AVAILABLE:
        print("ERROR: Selenium is not available.")
        print("\nTry installing it with:")
        print("  pip3 install selenium")
        print("\nOr use the alternative bookmarklet method (see bookmarklet.js)")
        sys.exit(1)

    # Setup and start
    if not recorder.setup_browser():
        print("Failed to setup browser. Exiting.")
        sys.exit(1)

    if not recorder.login():
        print("Failed to login. Please check credentials.")
        recorder.cleanup()
        sys.exit(1)

    # Navigate to SCORM
    scorm_id = input("Enter SCORM ID (default 2115): ").strip() or "2115"
    recorder.navigate_to_scorm(int(scorm_id))

    print("\n" + "=" * 50)
    print("RECORDING MODE")
    print("=" * 50)
    print("The browser is now open. Navigate through the course.")
    print("Content will be automatically captured.")
    print("Press Ctrl+C when done to save and exit.")
    print("=" * 50 + "\n")

    # Start auto-recording
    interval = input("Recording interval in seconds (default 5): ").strip() or "5"
    recorder.start_auto_recording(int(interval))

    recorder.cleanup()


if __name__ == "__main__":
    main()
