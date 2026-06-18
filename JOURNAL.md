# F.R.I.D.A.Y Development Journal

## The Initial Idea
The project started as a simple Python script to create a conversational AI. The goal quickly expanded into something much more ambitious: building a fully autonomous, local Omni-Agent capable of creating entire websites, PowerPoint presentations, and PDFs natively, mimicking Tony Stark's J.A.R.V.I.S.

## The Bugs & The Hurdles
1. **The Native Compilation Nightmare**: We initially attempted to fine-tune a model locally on Windows using `Unsloth` and `Triton`. Unfortunately, Triton is famously hostile to native Windows, resulting in missing binaries, compilation lockups, and endless driver issues.
2. **The Memory Amnesia**: Early versions of the agent had no persistent memory, meaning it would forget the context of a project if the server rebooted.
3. **The Storage Catastrophe**: Windows automatically maps the "Desktop" to OneDrive. When we downloaded a massive 5GB `.gguf` neural network, OneDrive aggressively tried to sync it, instantly maxing out cloud storage quotas and locking the files.

## How We Tackled It
1. **Pivoting to GGUF**: Instead of fighting Windows compilation, we shifted training to Google Colab. We exported the customized, fine-tuned weights as a `.gguf` file, downloaded it locally, and injected it directly into the Ollama engine using custom tool templates.
2. **Neuro-Symbolic Local RAG**: We built `database.py`, integrating `sqlite3` for fast relational chat history and `ChromaDB` for permanent, vector-based semantic memory.
3. **Storage Liberation**: We killed the Ollama background daemon holding the file locks, and physically migrated the entire architecture out of the OneDrive sync zone into the root local `C:\` drive.

## The Arsenal (Tools Used)
- **Ollama**: The localized LLM engine.
- **Llama 3.1 & LLaVA**: The core text and vision neural networks.
- **Flask-SocketIO**: For real-time, bi-directional token streaming.
- **PyAutoGUI**: For Robotic Process Automation (mouse/keyboard control).
- **Edge-TTS**: For Microsoft neural voice generation.
- **ChromaDB**: For vector embeddings and Long-Term Memory.
