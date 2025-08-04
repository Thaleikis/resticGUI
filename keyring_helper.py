import sqlite3

def init_db(conn):
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS repositories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            path TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()

def add_repository(conn, name, path, password):
    c = conn.cursor()
    c.execute('INSERT INTO repositories (name, path, password) VALUES (?, ?, ?)', (name, path, password))
    conn.commit()

def get_repositories(conn):
    c = conn.cursor()
    c.execute('SELECT id, name, path, password FROM repositories')
    return c.fetchall()
