# Jarvis - Virtual Assistant

Jarvis is a powerful, voice-enabled virtual assistant for Windows designed to automate system tasks, manage files, and interact with the web through voice commands or script execution.

## Features

### Senses
- **Listener**: Real-time voice recognition using [Vosk](https://alphacephei.com/vosk/).
- **Speaker**: High-quality text-to-speech engine powered by [Piper](https://github.com/rhasspy/piper).

### System Control
- **Power Management**: Shutdown, restart, and hibernate functionality.
- **Audio & Display**: Fine-tuned control over system volume and screen brightness.
- **Media Controls**: Play, pause, skip, and previous track support.
- **System Monitoring**: Real-time tracking of CPU usage, RAM consumption, disk I/O, and component temperatures.

### Automation & Interaction
- **Input Automation**: Simulate mouse clicks, scrolling, and keyboard input/shortcuts.
- **Window Management**: Identify and interact with active applications.
- **App Management**: Intelligent searching and launching of applications on your disk.

### File Management
- **Search & Organize**: Locate files across your system with pattern matching.
- **CRUD Operations**: Create, move, copy, and delete (to Recycle Bin) files and folders.
- **File Analysis**: Read and analyze file contents with encoding detection.

### Web & Media
- **Browsing**: Open URLs in your default browser.
- **Web Scraping**: Extract and analyze content from websites using both standard requests and headless browser rendering (Playwright).
- **YouTube Integration**: Search for videos directly and retrieve metadata.

## Prerequisites

- **Python**: Version 3.11 recommended.
- **Windows**: The core features are tailored for Windows using `WMI`, `pycaw`, and `winsound`.
- **System Libraries**:
  - [FFmpeg](https://ffmpeg.org/) (for `yt-dlp` and `PyAudio` support).
  - [Vosk Model](https://alphacephei.com/vosk/models): Requires a model folder (e.g., `vosk-model-es-0.42`) inside the `senses/` directory.

## Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd Jarvis
   ```

2. **Set up virtual environment**:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

4. **Models & Engines**:
   - Ensure the Vosk model is extracted to `senses/vosk-model-es-0.42`.
   - Ensure `piper.exe` and the `.onnx` voice models are present in `senses/piper_engine/` and `senses/voices/` respectively.

## Project Structure

- `core/`: Contains the logic for actions and the task executor.
- `senses/`: Voice input and output modules.
- `brain/`: Placeholder for NLP and command interpretation logic.
- `utils/`: Configuration and user preference storage.
- `venv/`: Local Python environment (ignored by Git).
