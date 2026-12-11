import os, sqlite3
import config

def get_db():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with open(os.path.join(os.path.dirname(__file__), "schema.sql")) as f:
        conn = get_db()
        conn.executescript(f.read())
        conn.commit()
        conn.close()
