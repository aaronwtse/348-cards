import os
import sqlite3

DB = 'cards.db'

if os.path.exists(DB):
    os.remove(DB)

conn = sqlite3.connect(DB)
with open('schema.sql') as f:
    conn.executescript(f.read())
conn.close()
print("done")