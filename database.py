import sqlite3
from datetime import datetime

def init_db():
    conn = sqlite3.connect('chat.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS pesan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama TEXT,
                    teks TEXT,
                    target TEXT,
                    waktu TEXT
                )''')
    conn.commit()
    conn.close()

def simpan_pesan(nama, teks, target='all'):
    conn = sqlite3.connect('chat.db')
    c = conn.cursor()
    waktu = datetime.now().isoformat()
    c.execute("INSERT INTO pesan (nama, teks, target, waktu) VALUES (?, ?, ?, ?)", (nama, teks, target, waktu))
    conn.commit()
    conn.close()

def ambil_pesan(limit=50):
    conn = sqlite3.connect('chat.db')
    c = conn.cursor()
    c.execute("SELECT nama, teks, target, waktu FROM pesan ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    # balikan dibalik biar urutan lama ke baru
    return [{'nama': r[0], 'teks': r[1], 'target': r[2], 'waktu': r[3]} for r in rows[::-1]]
