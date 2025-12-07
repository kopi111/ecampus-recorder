# 📚 eCampus Content Recorder

A simple tool to record and extract content from SCORM courses on Moodle-based eCampus platforms as you navigate through them.

![Python](https://img.shields.io/badge/Python-3.6+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Linux-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 Problem

SCORM courses contain interactive content (slides, quizzes, videos) that only displays when you click through them in a browser. You can't simply download the content as files.

## ✨ Solution

This tool captures content automatically as you navigate through your course, saving screenshots and extracted text for later review.

## 🚀 Quick Start

### Web UI (Recommended)

```bash
cd ~/ecampus_recorder
python3 webapp.py
```

A browser window opens with a simple interface:
1. Click the big **START** button
2. eCampus opens - log in and navigate your course
3. Screenshots are captured automatically every 5 seconds
4. Click **STOP** when done

### Alternative Methods

#### Browser Bookmarklet
1. Open `index.html` in your browser
2. Drag the "Extract Content" button to your bookmarks bar
3. Navigate to eCampus and click the bookmark to capture content

#### Simple Screenshot Recorder
```bash
./simple_recorder.sh 5  # Capture every 5 seconds
```

## 📁 Project Structure

```
ecampus_recorder/
├── webapp.py              # Web UI application (recommended)
├── recorder.py            # Python automation with Selenium
├── simple_recorder.sh     # Basic screenshot recorder
├── bookmarklet.js         # Browser bookmarklet code
├── index.html             # Instructions & bookmarklet setup
├── start.sh               # Quick start menu
├── extracted_content/     # Saved recordings
│   └── [session_id]/
│       └── screenshots/
│           ├── capture_0001.png
│           ├── capture_0002.png
│           └── ...
├── screenshots/           # Simple recorder output
└── logs/                  # Application logs
```

## 🛠️ Features

| Feature | Web UI | Bookmarklet | Screenshot Recorder |
|---------|--------|-------------|---------------------|
| Auto-capture | ✅ | ✅ | ✅ |
| Text extraction | ❌ | ✅ | ❌ |
| Screenshots | ✅ | ❌ | ✅ |
| No dependencies | ✅ | ✅ | ✅ |
| Works offline | ✅ | ✅ | ✅ |

## 📋 Requirements

### Minimum (Web UI & Simple Recorder)
- Python 3.6+
- Linux with one of:
  - `gnome-screenshot`
  - `scrot`
  - `imagemagick` (import command)

### Optional (Full Automation)
- Selenium: `pip3 install selenium`
- Firefox + geckodriver

## 💻 Usage Examples

### Recording a SCORM Course

1. **Start the recorder:**
   ```bash
   python3 webapp.py
   ```

2. **Click START** in the web interface

3. **Log into eCampus** and navigate to your course

4. **Go through the slides** - content is captured automatically

5. **Click STOP** when finished

6. **Find your recordings** in `extracted_content/[session_id]/screenshots/`

### Using the Bookmarklet

1. Open `index.html` and drag the bookmarklet to your bookmarks bar

2. Go to your eCampus course

3. Click the bookmark - a capture panel appears

4. Navigate through slides and click **Capture** or use **Auto** mode

5. Click **Download** to save as JSON + TXT files

## ⚙️ Configuration

Edit credentials in the Python files if needed:

```python
# In webapp.py or recorder.py
ECAMPUS_URL = "https://ecampus.npcj.edu.jm"
USERNAME = "your_username"
PASSWORD = "your_password"
```

## 📸 Screenshot Tools

The app automatically detects and uses available screenshot tools:

| Tool | Package | Install Command |
|------|---------|-----------------|
| gnome-screenshot | gnome-screenshot | `sudo apt install gnome-screenshot` |
| scrot | scrot | `sudo apt install scrot` |
| import | imagemagick | `sudo apt install imagemagick` |

## 🔧 Troubleshooting

### "No screenshot tool found"
Install one of the supported tools:
```bash
sudo apt install gnome-screenshot
# or
sudo apt install scrot
```

### Browser doesn't open
Manually open http://localhost:8888 after starting `webapp.py`

### Port already in use
Change the PORT variable in `webapp.py`:
```python
PORT = 8889  # or another available port
```

## 🎓 Use Cases

- 📖 Offline study material
- 📝 Creating study notes
- 🔄 Reviewing course content
- 📊 Progress documentation
- ♿ Accessibility needs

## ⚠️ Disclaimer

This tool is intended for personal educational use only. Please respect:
- Your institution's terms of service
- Copyright and intellectual property rights
- Course content usage policies

Only use this tool for courses you are legitimately enrolled in.

## 📄 License

MIT License - feel free to modify and distribute.

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

---

Made with ❤️ for NPCJ eCampus students
