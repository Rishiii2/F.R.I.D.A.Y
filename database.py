import sqlite3
import uuid
from datetime import datetime
import chromadb
import json

DB_FILE = 'friday_memory.db'

# Initialize ChromaDB for Long-Term Semantic Memory
chroma_client = chromadb.PersistentClient(path="./chroma_db")
learning_collection = chroma_client.get_or_create_collection(name="friday_learnings")

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Chats table
    c.execute('''CREATE TABLE IF NOT EXISTS chats
                 (id TEXT PRIMARY KEY, title TEXT, created_at TEXT, updated_at TEXT)''')
    # Messages table
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT, role TEXT, content TEXT, timestamp TEXT)''')
    conn.commit()
    conn.close()

# --- Chat History (SQLite) ---
def create_chat(title="New Conversation"):
    chat_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO chats (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)", 
              (chat_id, title, now, now))
    conn.commit()
    conn.close()
    return chat_id

def get_chats():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, title, updated_at FROM chats ORDER BY updated_at DESC")
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "title": r[1], "updated_at": r[2]} for r in rows]

def get_messages(chat_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT role, content FROM messages WHERE chat_id = ? ORDER BY id ASC", (chat_id,))
    rows = c.fetchall()
    conn.close()
    return [{"role": r[0], "content": r[1]} for r in rows]

def add_message(chat_id, role, content):
    now = datetime.now().isoformat()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Store string content even if it's a tool dict (serialize if needed)
    if isinstance(content, list) or isinstance(content, dict):
        content_str = json.dumps(content)
    else:
        content_str = str(content)
        
    c.execute("INSERT INTO messages (chat_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
              (chat_id, role, content_str, now))
    c.execute("UPDATE chats SET updated_at = ? WHERE id = ?", (now, chat_id))
    conn.commit()
    conn.close()


# --- Semantic Memory (ChromaDB) ---
def store_learning(topic: str, details: str) -> str:
    """Stores a learned concept, workflow, or solution into F.R.I.D.A.Y's long-term vector memory."""
    learning_id = str(uuid.uuid4())
    document = f"TOPIC: {topic}\nDETAILS: {details}"
    
    learning_collection.add(
        documents=[document],
        metadatas=[{"topic": topic, "timestamp": datetime.now().isoformat()}],
        ids=[learning_id]
    )
    return f"Learning successfully stored in long-term memory under topic: {topic}"

def recall_learnings(query: str, n_results=2) -> str:
    """Searches F.R.I.D.A.Y's vector memory for past learnings relevant to the query."""
    results = learning_collection.query(
        query_texts=[query],
        n_results=n_results
    )
    
    if not results['documents'] or not results['documents'][0]:
        return ""
        
    memory_context = "--- PAST LEARNINGS EXPERIENCED BY YOU ---\n"
    for doc in results['documents'][0]:
        memory_context += f"{doc}\n\n"
    return memory_context

init_db()
