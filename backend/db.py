# ARQUIVO: backend/db.py
import sqlite3
import json
from datetime import datetime

DB_NAME = "consultoria.db"

def init_db():
    """Cria a tabela se não existir."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            title TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            sender TEXT,
            content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def create_session(session_id, title="Nova Consulta"):
    """Cria uma nova consulta no banco."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT 1 FROM sessions WHERE session_id = ?", (session_id,))
    if not c.fetchone():
        c.execute("INSERT INTO sessions (session_id, title) VALUES (?, ?)", (session_id, title))
        conn.commit()
    conn.close()

def save_message(session_id, sender, content):
    """Salva uma mensagem no histórico."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO messages (session_id, sender, content) VALUES (?, ?, ?)", 
              (session_id, sender, content))
    conn.commit()
    conn.close()

def get_chat_history(session_id):
    """Recupera o histórico formatado para o Agente."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT sender, content FROM messages WHERE session_id = ? ORDER BY id ASC", (session_id,))
    rows = c.fetchall()
    conn.close()
    
    history_text = ""
    messages_list = [] 
    
    for sender, content in rows:
        role = "Paciente" if sender == "user" else "Nutricionista"
        history_text += f"{role}: {content}\n"
        messages_list.append({"sender": sender, "content": content})
        
    return history_text, messages_list

def get_all_sessions():
    """Retorna todas as consultas para a barra lateral."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT session_id, title, created_at FROM sessions ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    
    sessions = []
    for r in rows:
        sessions.append({"session_id": r[0], "title": r[1], "date": r[2]})
    return sessions


def delete_session(session_id):
    """Remove uma consulta e todas as suas mensagens."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
    c.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()