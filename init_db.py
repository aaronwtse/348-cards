import os
import sqlite3
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get('DB_PATH') or os.path.join(
    os.environ.get('RAILWAY_VOLUME_MOUNT_PATH', BASE_DIR), 'cards.db')

if '--if-missing' in sys.argv:
    # deploy mode 
    if os.path.exists(DB):
        print("database already exists, leaving it alone")
        sys.exit(0)
elif os.path.exists(DB):
    # local mode 
    os.remove(DB)

conn = sqlite3.connect(DB)
with open(os.path.join(BASE_DIR, 'schema.sql')) as f:
    conn.executescript(f.read())
conn.close()
print("created", DB)