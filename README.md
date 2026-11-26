# 🎙️ VoiceCraft Text-to-Speech (TTS) Studio

A versatile, multi-engine Text-to-Speech application for Windows featuring an interactive **HTML/JS Web Frontend** and a **Python CLI**.

---

## ✨ Features

- **🌐 Interactive Web Frontend (HTML, CSS, JS)**:
  - Modern, responsive dark UI with animated speech waveform visualizer.
  - Live Browser Speech Synthesis (zero latency, detects all installed system voices).
  - Neural Edge TTS with studio-quality audio generation and MP3 download.
  - Real-time Speed, Pitch, and Volume sliders.
  - File import (`.txt`), sample presets, and character/word counter.
  - Keyboard shortcuts (`Ctrl + Enter` to speak, `Esc` to stop).
- **⚡ Windows SAPI (Offline)**: Works 100% offline without internet. Instant playback and `.wav` export.
- **🌟 Microsoft Edge Neural TTS**: Ultra-realistic human-like neural voices across multiple accents (US, UK, Indian, etc.).
- **🌐 Google Text-to-Speech (gTTS)**: Multi-language support (Spanish, French, German, Hindi, and more).

---

## 🚀 Running the Web Frontend

### Option A: Launch with Local Neural Server (Recommended)
Double-click `run_web.bat` or run:
```powershell
cd "C:\All Projects\text-to-speech"
.\venv\Scripts\python.exe server.py
```
Then visit **`http://localhost:5000`** in your browser.

### Option B: Standalone Static Web Page
Simply open `web/index.html` directly in any web browser (Chrome, Edge, Firefox, Safari). It works immediately with your browser's built-in speech engine!

---

## 💻 Running the Command-Line Interface

### 1. Interactive CLI Menu
Double-click `run.bat` or run:
```powershell
.\venv\Scripts\python.exe main.py
```

### 2. Direct CLI Commands
- **Generate realistic neural speech to MP3:**
  ```powershell
  .\venv\Scripts\python.exe main.py --text "Hello world" --output speech.mp3
  ```
- **Convert a text file to audio:**
  ```powershell
  .\venv\Scripts\python.exe main.py --file sample.txt --output sample_audio.mp3
  ```
- **Offline speech (no internet required):**
  ```powershell
  .\venv\Scripts\python.exe main.py --text "Offline speech synthesis" --engine offline --output offline.wav
  ```

---

## 📁 Project Structure

```
text-to-speech/
├── web/
│   ├── index.html        # Modern Web UI
│   ├── style.css         # Dark theme styling & animations
│   └── script.js         # Web Speech API & Neural API integration
├── tts/
│   ├── __init__.py
│   ├── sapi_engine.py    # Offline Windows voice (SAPI)
│   ├── gtts_engine.py    # Google Text-to-Speech engine
│   ├── edge_engine.py    # Neural realistic TTS engine
│   └── audio_player.py   # Windows native audio playback
├── server.py             # Lightweight web server & API
├── main.py               # CLI tool & argument handler
├── sample.txt            # Sample text file for testing
├── requirements.txt      # Python dependencies
├── run_web.bat           # Launcher for Web Frontend
├── run.bat               # Launcher for CLI
└── README.md             # Documentation
```
