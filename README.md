# 🤖 Kairos — Your Fully Offline, Local AI Assistant

> **"Hey Kairos, do what I usually do."**
> Kairos reads your emails, replies to generic messages, flags complex ones, blocks your games, turns on dark mode, plays your focus playlist — all from one voice command. No cloud. No subscriptions. No surveillance.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python" />
  <img src="https://img.shields.io/badge/Ollama-Local%20LLM-green?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Status-In%20Development-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Platform-Windows%2011-lightblue?style=for-the-badge&logo=windows" />
  <img src="https://img.shields.io/badge/Privacy-100%25%20Offline-red?style=for-the-badge" />
</p>

---

## What Is Kairos

Kairos is a fully offline, voice-activated AI assistant for Windows 11 that runs entirely on your local GPU. It uses multiple specialized AI models for different tasks — one for reasoning, one for vision, one for coding — and switches between them automatically based on what you ask.

Unlike Alexa, Siri, or Google Assistant, **Kairos never sends a single word to any server.** Ever. Your conversations, habits, and data stay on your PC forever.

---

## What Kairos Can Do (Current Features)

### Voice Activation
- Always listening for **"Hey Kairos"** using openWakeWord (fully offline)
- Activates only on your voice, ignores background noise via Silero VAD

### Speech Understanding
- Transcribes your voice using **Faster-Whisper large-v3-turbo** on your GPU
- Handles both English and Bengali voice commands
- Near-instant transcription with sub-200ms latency on RTX 50-series GPUs

### Three Specialized AI Brains
Kairos uses three models for different tasks, switching between them automatically:

| Brain | Model | Purpose |
|---|---|---|
| Reasoning | deepseek-r1:14b | Complex multi-step thinking, planning, analysis |
| Vision | qwen2.5-vl:7b | Reading your screen, analyzing screenshots |
| Code | qwen2.5-coder:14b | Writing and executing Python/PowerShell scripts |
| Router | qwen2.5:1.5b | Always loaded, classifies your intent instantly |

### 4-Layer Memory System
Kairos remembers everything across sessions:

- **Working Memory** — Current conversation context (this session)
- **Episodic Memory** — Everything that ever happened ("last Tuesday you deleted 14 promo emails")
- **Semantic Memory** — Permanent facts about you (your name, university, preferences)
- **Procedural Memory** — HOW you do things (your morning routine, reply templates, blocked apps)

### Habit Learning
- Say **"Kairos remember I always do this"** and it records your sequence
- Say **"do what I usually do"** and it executes your full routine autonomously
- Habits stored as executable DAGs (Directed Acyclic Graphs) in LangGraph

### Morning Routine Automation
Say "Hey Kairos, do what I usually do" and Kairos:
1. Opens Gmail, reads all emails
2. Deletes promotional and spam (shows list first, asks confirmation)
3. Drafts replies to generic emails (shows drafts, waits for your approval)
4. Flags complex emails for your attention
5. Opens Messenger, auto-replies to generic messages
6. Holds complex messages and waits for you
7. Opens Claude for messages that need serious thought
8. Speaks a full summary of everything it did

### Focus Mode
Say **"Hey Kairos, focus mode"** and it:
- Blocks Steam, Epic Games, and other game launchers (edits hosts file)
- Enables Windows dark mode via PowerShell registry edit
- Plays your YouTube focus playlist

### Safety System
Kairos has a three-tier safety system that cannot be overridden:

**HARD BLOCKED — Kairos refuses and explains why:**
- Payments, bank transfers, purchases, crypto, wire transfers

**REQUIRES CONFIRMATION — Kairos shows a preview and waits for "yes":**
- Sending emails, deleting files, deleting emails, sending messages
- Uninstalling apps, modifying system files, posting to social media

**SAFE AUTONOMOUS — Executes immediately:**
- Reading emails/messages, opening apps, screenshots, playing music, dark mode, blocking games

### PC Control
- Takes fast screenshots with `mss`
- Clicks and navigates with `PyAutoGUI` and `OpenCV`
- Controls browsers with `Browser-use` and `Playwright`
- Reads text on screen with `EasyOCR` without loading the heavy vision model
- Controls Windows system settings with `pywin32` and `PowerShell`

### Dynamic Greetings
Kairos greets you differently based on time of day and how long you have been away:
- "Good morning Karan. Your briefing is ready." (first boot of the day)
- "Good afternoon, back at it." (returning after a few hours)
- "Hey, welcome back." (returning after a few minutes)
- "Up late Karan. You have one flagged email from earlier." (late night)

### Model Switching (Voice Commands)
```
"Kairos switch to Claude"        → opens Claude API with full context injected
"Kairos use the coder brain"     → loads qwen2.5-coder:14b
"Kairos switch to fast mode"     → loads 1.5B router for quick answers
"Kairos go back to normal"       → loads deepseek-r1:14b
"Kairos this needs serious help" → escalates to Claude with full context
```

---

## Planned Features (Coming Soon)

- [ ] Auto Daily Briefing — pre-generated at 6AM, spoken on boot
- [ ] Bengali Language Support — full bilingual voice commands and responses
- [ ] Local Knowledge Base RAG — ask Kairos about your own lecture notes and lab manuals
- [ ] Proactive Alerts — "Your GPU has been at 85°C for 10 minutes"
- [ ] Context-Aware Reminders — "Remind me next time I open WhatsApp to reply to X"
- [ ] Voice Notes to Memory — "Kairos remember this formula..."
- [ ] Auto File Organizer — classifies and moves files in your Downloads folder
- [ ] Class Recorder — records lectures, transcribes, saves searchable summaries
- [ ] System Health Monitor — GPU temp, VRAM, CPU, RAM warnings
- [ ] Personality Profiles — study mode, casual mode, presentation mode
- [ ] Code Review Assistant — auto-reviews your .py and .c files on save
- [ ] Auto Screenshot Journal — silent screenshot every 30 minutes, searchable by time
- [ ] BizBattle Pitch Coach — listens to your practice pitch, gives feedback
- [ ] App Usage Analytics — fully local weekly report of your app usage time
- [ ] Predictive Actions — after 30 days, Kairos predicts what you will do next
- [ ] Multi-Device Sync — sync Kairos memory to phone over local WiFi
- [ ] Web Search — SearXNG self-hosted or Brave Search API (fully private)

---

## Hardware Requirements

### Recommended (Full Kairos)
- GPU: NVIDIA RTX 3070 or better with 10GB+ VRAM
- RAM: 16GB DDR4/DDR5
- Storage: 50GB free space
- OS: Windows 11

### Minimum (Kairos Lite — coming soon)
- GPU: NVIDIA GTX 1660 or RTX 3060 with 6GB VRAM
- RAM: 8GB
- Storage: 15GB free space

### No GPU (Kairos Cloud — coming soon)
- Any PC with internet connection
- Uses Claude API or GPT-4o mini as the brain
- ~$5-10/month in API costs

---

## Installation Guide

### Step 1: Install Python 3.11

Download from: **https://www.python.org/downloads/release/python-3119/**

Click **Windows installer (64-bit)** — the one marked "Recommended".

> **IMPORTANT:** On the first installer screen, check **"Add Python to PATH"** before clicking Install Now.

Verify in Command Prompt:
```bash
python --version
# Should print: Python 3.11.9

pip --version
# Should print: pip 24.x.x
```

---

### Step 2: Install ffmpeg

Download from: **https://www.gyan.dev/ffmpeg/builds/**

Click **ffmpeg-release-essentials.zip** (around 103MB).

Extract to `C:\ffmpeg`, then add to PATH:
1. Search "Environment Variables" in Windows search
2. System Variables → Path → Edit → New
3. Type `C:\ffmpeg\bin`
4. Click OK on everything

Verify:
```bash
ffmpeg -version
```

---

### Step 3: Install Ollama

Download from: **https://ollama.com**

Click **Download for Windows** and run the installer like a normal app.

Verify:
```bash
ollama --version
```

---

### Step 4: Set Up Project Folder

```bash
mkdir C:\Kairos
cd C:\Kairos
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install uv
```

Your terminal should now show **(venv) C:\Kairos>**

> From this point forward always activate the venv before working on Kairos:
> ```bash
> cd C:\Kairos
> venv\Scripts\activate
> ```

---

### Step 5: Install All Python Packages

Run these one by one, letting each finish before the next:

```bash
uv pip install anthropic langchain langchain-community langgraph
```
```bash
uv pip install chromadb mem0ai pydantic loguru watchdog apscheduler
```
```bash
uv pip install pyautogui opencv-python pillow mss easyocr
```
```bash
uv pip install pywin32 psutil pynvml tenacity pystray keyring
```
```bash
uv pip install sounddevice scipy numpy faster-whisper
```
```bash
uv pip install pvporcupine pvrecorder playwright pyaudio
```
```bash
uv pip install openwakeword nvidia-cublas-cu12 nvidia-ml-py
```
```bash
uv pip install torchmetrics torchinfo pytorch-lightning
```
```bash
uv pip install audiomentations torch-audiomentations
```
```bash
uv pip install pronouncing mutagen librosa audioread speechbrain
```
```bash
uv pip install torchaudio datasets transformers tqdm requests
```
```bash
playwright install chromium
```

---

### Step 6: Pull All AI Models

Run these in parallel (open separate terminal windows for each):

```bash
# Router model (1GB - downloads in under 1 minute)
ollama pull qwen2.5:1.5b

# Reasoning brain (9GB - takes 10-20 minutes)
ollama pull deepseek-r1:14b

# Vision brain (6GB - takes 10-15 minutes)
ollama pull qwen2.5vl:7b

# Coder brain (9GB - takes 10-20 minutes)
ollama pull qwen2.5-coder:14b

# Embeddings (1.2GB - takes 2-3 minutes)
ollama pull bge-m3
```

Total download: approximately 26GB. Expect 1-2 hours depending on internet speed.

Verify all models downloaded:
```bash
ollama list
```

You should see all 5 models listed.

Test a model works:
```bash
ollama run deepseek-r1:14b "say hello as Kairos in one sentence"
```

---

### Step 7: Set Up Wake Word Detection

Kairos uses **openWakeWord** for wake word detection (free, open source).

Download the pretrained models:
```python
python -c "import openwakeword; openwakeword.utils.download_models()"
```

Record your custom "Hey Kairos" voice samples:
```bash
mkdir C:\Kairos\wake_word
mkdir C:\Kairos\wake_word\positive
mkdir C:\Kairos\wake_word\negative
python record_samples.py    # say "Hey Kairos" 30 times
python record_negative.py   # say random things 30 times
```

> More steps for wake word training will be added here as the feature is completed.

---

### Step 8: Test Speech to Text

```bash
python test_whisper.py
```

Say something clearly when it says "Recording 5 seconds". It should transcribe your voice accurately.

---

## VRAM Management

Kairos runs one model at a time and your Gen4 SSD loads each model in 2-3 seconds.

**Important:** Close GPU-heavy apps before running Kairos:
- Lively Wallpaper (uses significant VRAM for animated wallpapers)
- Too many browser tabs
- Other AI applications

Check your VRAM usage anytime:
```bash
nvidia-smi
```

You want below 4GB used before starting Kairos so the 9GB models load cleanly.

---

## Common Errors and Fixes

### "ollama is not recognized"
Close all terminals, open a fresh one. Ollama needs a terminal restart after installation.

### "cublas64_12.dll is not found"
```bash
uv pip install nvidia-cublas-cu12
```

### "ModuleNotFoundError" for any package
```bash
uv pip install <package-name>
```

### Model runs slow / not using GPU
Check VRAM with `nvidia-smi`. Close Lively Wallpaper and unnecessary browser tabs. VRAM needs to be below 4GB free for 14B models to load on GPU.

### pyaudio install fails
```bash
pip install pipwin
pipwin install pyaudio
```

### Wake word not detecting
The pretrained "hey jarvis" model works at around 57% accuracy for voices it was not trained on. Custom "hey Kairos" training on your voice improves this to 90%+.

---

## Project Structure

```
C:\Kairos\
  venv\                        Python virtual environment
  wake_word\
    positive\                  Your "Hey Kairos" voice recordings
    negative\                  Random voice recordings for training
    model\                     Trained wake word model
  memory\
    chromadb\                  Long-term semantic memory database
    jarvis_memory.json         Rolling short-term memory
    habits.yaml                Your stored routines
    kairos.db                  SQLite execution logs
  kairos_core.py               Main orchestration loop (LangGraph)
  wake_word.py                 Wake word detection module
  stt.py                       Speech to text module
  tts.py                       Text to speech module
  llm_handler.py               LLM routing and inference
  memory_manager.py            4-layer memory system
  safety.py                    Safety system and action gates
  habit_executor.py            Habit loading and execution
  model_switcher.py            Model switching with context handoff
  executor.py                  Safe Python/PowerShell execution
  greeter.py                   Dynamic greeting system
  record_samples.py            Wake word recording tool
  record_negative.py           Negative sample recording tool
  test_whisper.py              Whisper STT test
  test_wake.py                 Wake word detection test
  CONTEXT.md                   Full project context for AI handoff
```

---

## Why Kairos Is Different From Other Local AI Assistants

| Feature | Kairos | DecisionsAI | PyGPT | Mycroft |
|---|---|---|---|---|
| Fully offline | Yes | Yes | Partial | Yes |
| Habit learning | Yes | No | No | No |
| 4-layer memory | Yes | No | Basic | No |
| Safety system | Yes | No | No | No |
| Bengali support | Yes | No | No | No |
| Multi-brain architecture | Yes | No | No | No |
| Email + Messenger automation | Yes | No | No | No |
| Learns YOUR routines | Yes | No | No | No |
| "Do what I usually do" | Yes | No | No | No |

---

## Tech Stack

| Component | Technology |
|---|---|
| Wake Word | openWakeWord |
| Speech to Text | faster-whisper large-v3-turbo |
| Voice Activity Detection | Silero VAD |
| Reasoning LLM | deepseek-r1:14b via Ollama |
| Vision LLM | qwen2.5-vl:7b via Ollama |
| Code LLM | qwen2.5-coder:14b via Ollama |
| Router | qwen2.5:1.5b via Ollama |
| TTS English | Kokoro-82M |
| TTS Bengali | MeloTTS |
| Language Detection | langdetect |
| Orchestration | LangGraph |
| Short-term Memory | Rolling JSON |
| Long-term Memory | ChromaDB + Mem0 |
| Embeddings | BGE-M3 |
| Habit Storage | habits.yaml + SQLite |
| PDF Parsing | Docling / Marker |
| Browser Automation | Browser-use + Playwright |
| Screen Control | mss + PyAutoGUI + OpenCV |
| OCR Fallback | EasyOCR |
| OS Control | pywin32 + PowerShell |
| JSON Validation | pydantic |
| Logging | loguru |
| File Watching | watchdog |
| Scheduling | APScheduler |
| GPU Monitoring | pynvml |
| Password Storage | keyring |
| Retry Logic | tenacity |
| Windows Service | NSSM |
| System Tray | pystray |
| Package Manager | uv |

---

## Contributing

This project is in active development. Contributions, bug reports, and feature suggestions are welcome.

If you build something on top of Kairos or create a Kairos Lite version for lower-end hardware, please open a pull request or create an issue.

---

## License

This project is open source. All models used (deepseek-r1, qwen2.5, BGE-M3, openWakeWord, faster-whisper, LangGraph) are licensed under MIT or Apache 2.0 and allow commercial use.

---

## About

Built by **Karan Joy Kundu**, 1st year ECE student at KUET (Khulna University of Engineering and Technology), Bangladesh.

Also check out: [MISCS CPU Simulator](https://github.com/KaranJoyKundu/MISCS) — a C-based fetch-decode-execute CPU simulator.

---

> Kairos runs 100% on your hardware. No cloud. No API keys required for core functionality. No data ever leaves your PC.
