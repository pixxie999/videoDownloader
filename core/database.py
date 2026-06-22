import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create wishlist table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS wishlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE NOT NULL,
            title TEXT,
            platform TEXT,
            added_at TEXT
        )
    ''')
    
    # Create history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            title TEXT,
            platform TEXT,
            file_path TEXT,
            downloaded_at TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def add_to_wishlist(url, title, platform="Unknown"):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    added_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute('''
            INSERT INTO wishlist (url, title, platform, added_at)
            VALUES (?, ?, ?, ?)
        ''', (url, title, platform, added_at))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Already exists
        return False
    finally:
        conn.close()

def get_wishlist():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, url, title, platform, added_at FROM wishlist ORDER BY id DESC')
    items = cursor.fetchall()
    conn.close()
    return [{"id": row[0], "url": row[1], "title": row[2], "platform": row[3], "added_at": row[4]} for row in items]

def remove_from_wishlist(item_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM wishlist WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()

def add_to_history(url, title, platform, file_path):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    downloaded_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute('''
        INSERT INTO history (url, title, platform, file_path, downloaded_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (url, title, platform, file_path, downloaded_at))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, url, title, platform, file_path, downloaded_at FROM history ORDER BY id DESC')
    items = cursor.fetchall()
    conn.close()
    return [{"id": row[0], "url": row[1], "title": row[2], "platform": row[3], "file_path": row[4], "downloaded_at": row[5]} for row in items]

def remove_from_history(item_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM history WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()
