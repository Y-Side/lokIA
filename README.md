# LokIA - AI Personal Assistant

**LokIA** is a sophisticated personal AI assistant designed to bridge the gap between **Large Language Models** and local operating system control. Powered by **Google Gemini**, it provides a voice and text-controlled interface to automate complex workflows, manage system resources, and analyze web content in real-time.

---

## Key Features

### System and Hardware Control
- **Power Management**: Voice-activated shutdown, restart, and sleep modes.
- **Hardware Interaction**: Dynamic control of system volume and screen brightness.
- **Resource Monitoring**: Real-time analysis of CPU, RAM, and network usage.
- **Automation**: Execute keyboard shortcuts and mouse actions (click, scroll, text input).

### Advanced File Management
- **Smart CRUD**: Create, move, copy, and delete files/folders with ease.
- **Secure Operations**: Built-in **Path Blacklist** to protect sensitive system directories (*System32, Program Files, AppData, etc.*).
- **Deep Search**: Recursive file searching with support for wildcards.
- **Content Analysis**: Read and summarize local files (supports various encodings).

### Web and Multimedia
- **Web Intelligence**: Analyze and extract text from any website using **Playwright** (Headless) and **BeautifulSoup**.
- **YouTube Integration**: Search and extract metadata/transcripts from YouTube videos using **yt-dlp**.
- **Navigation**: Instant URL opening and web searches.

### Human-Machine Interface
- **Voice Recognition**: Offline speech-to-text powered by **Vosk**.
- **Neural TTS**: High-quality text-to-speech for natural interaction.
- **Vision**: Capture and save screenshots of current activity.

---

## Technology Stack

- **Core Engine**: Python 3.10+
- **AI Brain**: Google Generative AI (Gemini)
- **Voice Processing**: Vosk API
- **OS Interaction**: PyAutoGUI, psutil, pycaw
- **Web Scraping**: Playwright, BeautifulSoup
- **Frontend**: Eel (Desktop-Web Hybrid UI)

---

## Getting Started

### Prerequisites
- Python 3.10 or higher.
- A **Google Gemini API Key**.

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/youruser/LokIA.git
   cd LokIA
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

5. **Run the application**:
   ```bash
   python main.py
   ```

---

## Project Structure

```text
LokIA/
├── brain/          # Gemini AI integration and logic
├── core/           # Action executor and system logic (actions.py)
├── frontend/       # UI components (Eel/HTML/JS)
├── senses/         # Voice recognition (ear) and TTS (mouth)
├── utils/          # Preferences and application mappings
├── main.py         # Entry point
└── config.py       # Configuration and preference management
```

---

## Security Note

This assistant includes a robust security layer in `core/actions.py` that prevents operations (moving, deleting, creating) on sensitive system paths to ensure system stability.

---

## License

This project is licensed under the **MIT License** - see the LICENSE file for details.

---
*Developed by the Y-Side.*
