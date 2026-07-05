import sqlite3
from datetime import datetime
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "leads.db")

def get_connection():
    """Retorna una conexión a la base de datos SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Inicializa la base de datos y crea las tablas necesarias si no existen."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabla de leads
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            place_id TEXT UNIQUE,
            name TEXT NOT NULL,
            address TEXT,
            phone TEXT,
            website TEXT,
            rating REAL,
            user_ratings_total INTEGER,
            niche TEXT,
            recommended_service TEXT,
            ai_analysis TEXT,
            status TEXT DEFAULT 'Nuevo',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_lead(lead_data):
    """
    Guarda un lead en la base de datos.
    Si ya existe (basado en place_id), no hace nada para evitar duplicados.
    """
    conn = get_connection()
    cursor = conn.cursor()
    
    now = datetime.now().isoformat()
    try:
        cursor.execute("""
            INSERT INTO leads (
                place_id, name, address, phone, website, rating, 
                user_ratings_total, niche, recommended_service, ai_analysis, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            lead_data.get('place_id'),
            lead_data.get('name'),
            lead_data.get('address'),
            lead_data.get('phone'),
            lead_data.get('website'),
            lead_data.get('rating'),
            lead_data.get('user_ratings_total'),
            lead_data.get('niche'),
            lead_data.get('recommended_service'),
            lead_data.get('ai_analysis'),
            now
        ))
        conn.commit()
        inserted = True
    except sqlite3.IntegrityError:
        # El lead ya existe en la BD
        inserted = False
    finally:
        conn.close()
        
    return inserted

def get_all_leads(niche=None):
    """Obtiene todos los leads guardados, opcionalmente filtrados por nicho."""
    conn = get_connection()
    cursor = conn.cursor()
    
    if niche:
        cursor.execute("SELECT * FROM leads WHERE niche = ? ORDER BY id DESC", (niche,))
    else:
        cursor.execute("SELECT * FROM leads ORDER BY id DESC")
        
    rows = cursor.fetchall()
    conn.close()
    
    # Convertir a lista de diccionarios
    return [dict(row) for row in rows]

def update_lead_status(lead_id, new_status):
    """Actualiza el estado de un lead (ej. de 'Nuevo' a 'Contactado')."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE leads SET status = ? WHERE id = ?", (new_status, lead_id))
    conn.commit()
    conn.close()
