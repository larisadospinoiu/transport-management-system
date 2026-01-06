import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'firma_1.db')
print(f"Verificare bază de date: {db_path}")
print(f"Există: {os.path.exists(db_path)}")

if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"\nTabele existente: {tables}")
    conn.close()
