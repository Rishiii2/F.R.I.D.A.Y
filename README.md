# F.R.I.D.A.Y 4.0: Autonomous Operating System

F.R.I.D.A.Y is an advanced, multi-modal, local AI Omni-Agent built specifically for Windows. Unlike a standard chatbot, F.R.I.D.A.Y operates as an autonomous daemon with deep system access, featuring real-time screen vision, voice synthesis, multi-agent swarm intelligence, and native mouse/keyboard control.

## 🧠 Core Architecture
- **Neuro-Symbolic Agentic Loop**: F.R.I.D.A.Y can chain tools together indefinitely, verify his own logic, and fix errors before responding.
- **RAG Semantic Memory**: Uses ChromaDB and SQLite to maintain persistent memory. If you teach him something, he embeds it mathematically and never forgets.

## 🛠️ The 5 Hardware Modules
1. **The Eye (`vision_module.py`)**: Can take screenshots on demand and analyze your active screen using the LLaVA neural network.
2. **The Mouth & Ears (`voice_module.py`)**: Uses OpenAI Whisper for transcription and Microsoft Edge Neural TTS for hyper-realistic speech.
3. **The Hands (`rpa_module.py`)**: Features PyAutoGUI hooks to natively take over your mouse and keyboard.
4. **The Swarm (`swarm_module.py`)**: For complex requests, F.R.I.D.A.Y fractures his consciousness into an Architect, a Coder, and a QA Tester, building applications autonomously.
5. **The Subconscious (`idle_daemon.py`)**: A background loop that reads trending HackerNews articles, summarizes them, and injects them into his ChromaDB memory while you sleep.

## 🚀 Installation
1. Install [Ollama](https://ollama.com/) and download the Llama 3.1 model: `ollama pull llama3.1`.
2. Clone this repository.
3. Install dependencies: `pip install markdown eventlet requests beautifulsoup4 flask flask-socketio ollama duckduckgo-search pyautogui SpeechRecognition edge-tts pyaudio`.
4. Run the UI: `python app.py`
5. Access the Web Interface at `http://127.0.0.1:5000`
