import sqlite3

# Database file path constant
DB_FILE = "restic_gui.db"

# Expected schema for repositories table
REPO_COLUMNS = [
    ("id", "INTEGER PRIMARY KEY AUTOINCREMENT"),
    ("name", "TEXT NOT NULL DEFAULT ''"),
    ("backend", "TEXT NOT NULL DEFAULT ''"),
    ("location", "TEXT NOT NULL DEFAULT ''"),
    ("password", "TEXT NOT NULL DEFAULT ''")
]

def init_db():
    """Initialize the database and repositories table, and apply schema migrations if needed."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Create table if not exists with up-to-date schema
    column_defs = ", ".join([f"{col} {ctype}" for col, ctype in REPO_COLUMNS])
    c.execute(f"CREATE TABLE IF NOT EXISTS repositories ({column_defs})")
    # Get existing columns
    c.execute("PRAGMA table_info(repositories)")
    existing_cols = [row[1] for row in c.fetchall()]
    # Add missing columns if any
    for col, ctype in REPO_COLUMNS:
        if col not in existing_cols:
            # Remove PRIMARY KEY or AUTOINCREMENT for ALTER TABLE
            ctype_alter = ctype.replace("PRIMARY KEY AUTOINCREMENT", "").replace("NOT NULL", "").strip()
            # Default to TEXT if not specified
            if not ctype_alter:
                ctype_alter = "TEXT"
            c.execute(f"ALTER TABLE repositories ADD COLUMN {col} {ctype_alter}")
    conn.commit()
    conn.close()

def add_repository(name, backend, location, password):
    """Add a new repository record to the repositories table."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute(
        "INSERT INTO repositories (name, backend, location, password) VALUES (?, ?, ?, ?)",
        (name, backend, location, password)
    )
    conn.commit()
    conn.close()

def get_repositories():
    """Fetch all repository records from the repositories table."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, name, backend, location, password FROM repositories")
    rows = c.fetchall()
    conn.close()
    return rows
