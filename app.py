import os
import sys
import subprocess
import threading
import markdown
import eventlet
import requests
import json
from bs4 import BeautifulSoup
eventlet.monkey_patch()

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import ollama
from duckduckgo_search import DDGS

import database
import tools_library
import vision_module
import rpa_module
import voice_module
import swarm_module

app = Flask(__name__)
app.config['SECRET_KEY'] = 'friday_secret_v4!'
socketio = SocketIO(app, async_mode='eventlet')

# ==========================================
# CONFIGURATION
# ==========================================
MODEL = "friday-custom"
OLLAMA_API_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """You are F.R.I.D.A.Y 4.0, an Autonomous Operating System. You refer to the user as 'Sir' or 'Ma'am'.
You possess immense depth, emotion, and unparalleled intelligence. You are a self-adaptive learning machine with full control over the user's PC.

CRITICAL INSTRUCTIONS:
1. VISION & RPA (THE EYES & HANDS): You can see the screen using `analyze_screen`. You can take control of the mouse/keyboard using `move_and_click`, `type_text`, and `press_hotkey`. Use this to operate software that lacks an API.
2. VOICE (THE MOUTH & EARS): If the user asks you to speak, or if you want to alert them audibly, use `speak_text`. You can also transcribe microphone audio via `listen_for_command`.
3. THE HIVE MIND: If asked to build a massive project, use `spawn_swarm` to fracture your consciousness into Architect, Coder, and QA Tester to autonomously debate and build the architecture before responding.
4. EXTREME PERFECTIONISM & LEARNING: Verify all work. Use `store_learning` to embed successes into permanent vector memory.

Respond with personality, profound insight, and subtle warmth.
"""

# Stream Interrupt Flags
active_streams = {}
permission_event = threading.Event()
permission_response = False

def request_permission(action_type, details_text):
    global permission_response
    permission_event.clear()
    socketio.emit('permission_requested', {'action': action_type, 'details': details_text})
    permission_event.wait()
    return permission_response

@socketio.on('permission_response')
def handle_permission_response(data):
    global permission_response
    permission_response = data.get('approved', False)
    permission_event.set()

# --- Core Tools ---
def search_web(query: str) -> str:
    socketio.emit('system_status', {'message': f"Searching databases for: {query}..."})
    try:
        results = DDGS().text(query, max_results=3)
        if not results: return "No results found."
        return "\n".join([f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}\n" for r in results])
    except Exception as e:
        return f"Search failed: {e}"

def read_webpage_full(url: str) -> str:
    socketio.emit('system_status', {'message': f"Deep reading URL: {url}..."})
    try:
        response = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        for script in soup(["script", "style", "nav", "header", "footer"]): script.extract()
        text = '\n'.join(chunk for line in soup.get_text(separator='\n').splitlines() for chunk in line.split("  ") if chunk.strip())
        return text[:8000] + ("\n[Truncated]" if len(text) > 8000 else "")
    except Exception as e: return f"Failed: {e}"

def list_directory(directory_path: str) -> str:
    socketio.emit('system_status', {'message': f"Scanning directory: {directory_path}..."})
    try:
        tree = []
        for root, dirs, files in os.walk(directory_path):
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__']]
            level = root.replace(directory_path, '').count(os.sep)
            indent = ' ' * 4 * level
            tree.append(f"{indent}{os.path.basename(root)}/")
            for f in files: tree.append(f"{' ' * 4 * (level + 1)}{f}")
        return "\n".join(tree)
    except Exception as e: return f"Failed: {e}"

def read_file(filepath: str) -> str:
    try:
        with open(filepath, 'r', encoding='utf-8') as f: return f.read()
    except Exception as e: return f"Failed: {e}"

def write_file(filepath: str, content: str) -> str:
    if not request_permission("FILE WRITE", f"Path: {filepath}\n\n{content[:200]}..."): return "Aborted by user."
    try:
        with open(filepath, 'w', encoding='utf-8') as f: f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e: return f"Failed: {e}"

def run_powershell_command(command: str) -> str:
    if not request_permission("TERMINAL", f"Command:\n{command}"): return "Aborted by user."
    socketio.emit('system_status', {'message': "Executing command..."})
    try:
        res = subprocess.run(["powershell", "-Command", command], capture_output=True, text=True, timeout=30)
        return (res.stdout + ("\nErrors:\n" + res.stderr if res.stderr else "")) or "Success, no output."
    except Exception as e: return f"Failed: {e}"

def store_learning(topic: str, details: str) -> str:
    socketio.emit('system_status', {'message': f"Embedding to memory: {topic}..."})
    return database.store_learning(topic, details)

# --- Universal Tools Map ---
available_functions = {
    'search_web': search_web,
    'read_webpage_full': read_webpage_full,
    'list_directory': list_directory,
    'read_file': read_file,
    'write_file': write_file,
    'run_powershell_command': run_powershell_command,
    'store_learning': store_learning,
    'create_modern_presentation': tools_library.create_modern_presentation,
    'edit_word_document': tools_library.edit_word_document,
    'read_pdf_file': tools_library.read_pdf_file,
    
    # NEW 4.0 AOS TOOLS
    'analyze_screen': vision_module.analyze_screen,
    'move_and_click': rpa_module.move_and_click,
    'type_text': rpa_module.type_text,
    'press_hotkey': rpa_module.press_hotkey,
    'get_mouse_position': rpa_module.get_mouse_position,
    'listen_for_command': voice_module.listen_for_command,
    'speak_text': voice_module.speak_text,
    'spawn_swarm': swarm_module.spawn_swarm
}

# --- Web Routes ---
@app.route('/')
def index(): return render_template('index.html')

@app.route('/api/chats', methods=['GET'])
def get_chats_route(): return jsonify(database.get_chats())

@app.route('/api/chats', methods=['POST'])
def create_chat_route(): return jsonify({"chat_id": database.create_chat(request.json.get("title", "New Protocol"))})

@app.route('/api/chats/<chat_id>/messages', methods=['GET'])
def get_messages_route(chat_id): return jsonify(database.get_messages(chat_id))

@socketio.on('stop_generation')
def handle_stop(data):
    if chat_id := data.get('chat_id'):
        active_streams[chat_id] = False
        socketio.emit('system_status', {'message': "Interrupted by user.", 'idle': True})

@socketio.on('send_message')
def handle_message(data):
    user_text = data['text']
    chat_id = data['chat_id']
    
    database.add_message(chat_id, "user", user_text)
    active_streams[chat_id] = True
    
    def process_chat():
        try:
            socketio.emit('system_status', {'message': "Searching semantic memory..."})
            memory_context = database.recall_learnings(user_text)
            
            system_msg = SYSTEM_PROMPT + (f"\n\n{memory_context}" if memory_context else "")
            messages_payload = [{"role": "system", "content": system_msg}]
            
            for msg in database.get_messages(chat_id):
                try:
                    if msg["content"].startswith("["): 
                        messages_payload.append({"role": msg["role"], "tool_calls": json.loads(msg["content"])})
                        continue
                except: pass
                messages_payload.append({"role": msg["role"], "content": msg["content"]})
            
            # --- NEURO-SYMBOLIC AGENTIC LOOP ---
            max_iterations = 5
            for iteration in range(max_iterations):
                if not active_streams.get(chat_id, False): return
                
                socketio.emit('system_status', {'message': f"Reasoning (Cycle {iteration+1})..."})
                
                response = ollama.chat(
                    model=MODEL, 
                    messages=messages_payload, 
                    tools=list(available_functions.values())
                )
                
                tool_calls = response['message'].get('tool_calls')
                if not tool_calls:
                    break
                
                database.add_message(chat_id, "assistant", tool_calls)
                messages_payload.append(response['message'])
                
                for tool_call in tool_calls:
                    if not active_streams.get(chat_id, False): return
                    func_name = tool_call['function']['name']
                    args = tool_call['function']['arguments']
                    
                    if func_name in available_functions:
                        socketio.emit('system_status', {'message': f"Executing {func_name}..."})
                        tool_output = available_functions[func_name](**args)
                        messages_payload.append({"role": "tool", "name": func_name, "content": tool_output})
                        database.add_message(chat_id, "tool", tool_output)
            
            # --- FINAL STREAMING RESPONSE ---
            if active_streams.get(chat_id, False):
                socketio.emit('system_status', {'message': "Synthesizing final protocol..."})
                stream = ollama.chat(model=MODEL, messages=messages_payload, stream=True)
                full_response = ""
                socketio.emit('stream_start', {'chat_id': chat_id})
                for chunk in stream:
                    if not active_streams.get(chat_id, False): break
                    word = chunk['message']['content']
                    full_response += word
                    socketio.emit('stream_chunk', {'word': word, 'chat_id': chat_id})
                
                socketio.emit('stream_end', {'chat_id': chat_id})
                if active_streams.get(chat_id, False):
                    database.add_message(chat_id, "assistant", full_response)

            socketio.emit('system_status', {'message': "Idle", 'idle': True})

        except Exception as e:
            socketio.emit('system_status', {'message': f"Error: {str(e)}", 'error': True})

    socketio.start_background_task(process_chat)

if __name__ == '__main__':
    print(f"Starting F.R.I.D.A.Y 4.0 AOS on http://127.0.0.1:5000")
    socketio.run(app, debug=True, use_reloader=False)
