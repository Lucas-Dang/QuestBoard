# db.py — temporary plain-SQLite backend (no encryption yet)
# We will swap to SQLCipher later by changing only this file.

from pathlib import Path
import sqlite3
from datetime import datetime

DB_DIR = Path("data")
DB_PATH = DB_DIR / "questboard.db"

DDL = [
    # tasks
    """
    CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY,
        title TEXT,
        notes TEXT,
        type TEXT,
        state TEXT,
        priority INT,
        estimate_min INT,
        start_at TEXT,
        due_at TEXT,
        recurrence_json TEXT,
        created_at TEXT,
        updated_at TEXT,
        tags_json TEXT
    );
    """,
    # quests
    """
    CREATE TABLE IF NOT EXISTS quests(
        id INTEGER PRIMARY KEY,
        title TEXT,
        summary TEXT,
        created_at TEXT,
        updated_at TEXT
    );
    """,
    # quest_steps
    """
    CREATE TABLE IF NOT EXISTS quest_steps(
        id INTEGER PRIMARY KEY,
        quest_id INT,
        task_id INT,
        order_index INT,
        depends_on_ids_json TEXT
    );
    """,
    # streaks
    """
    CREATE TABLE IF NOT EXISTS streaks(
        id INTEGER PRIMARY KEY,
        kind TEXT,
        current_count INT,
        best_count INT,
        updated_at TEXT
    );
    """,
    # progress_log
    """
    CREATE TABLE IF NOT EXISTS progress_log(
        id INTEGER PRIMARY KEY,
        task_id INT,
        action TEXT,
        at TEXT,
        delta_xp INT,
        delta_coins INT,
        meta_json TEXT
    );
    """,
    # wallet (single row id=1)
    """
    CREATE TABLE IF NOT EXISTS wallet(
        id INTEGER PRIMARY KEY CHECK(id=1),
        coins INT
    );
    """,
    # store_items + purchases
    """
    CREATE TABLE IF NOT EXISTS store_items(
        id INTEGER PRIMARY KEY,
        code TEXT,
        name TEXT,
        cost_coins INT
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS purchases(
        id INTEGER PRIMARY KEY,
        item_code TEXT,
        qty INT,
        purchased_at TEXT
    );
    """,
    # settings
    """
    CREATE TABLE IF NOT EXISTS settings(
        key TEXT PRIMARY KEY,
        value TEXT
    );
    """,
    # llm_log
    """
    CREATE TABLE IF NOT EXISTS llm_log(
        id INTEGER PRIMARY KEY,
        ts TEXT,
        prompt TEXT,
        response TEXT
    );
    """
]

def open_db() -> sqlite3.Connection:
    """Open plain SQLite for now; enable WAL; create folders."""
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn

def init_schema(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    for stmt in DDL:
        cur.execute(stmt)
    # seed wallet row if missing
    cur.execute("INSERT OR IGNORE INTO wallet(id, coins) VALUES (1, 0);")
    conn.commit()

def now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"

if __name__ == "__main__":
    con = open_db()
    init_schema(con)
    print(f"DB ready at {DB_PATH.resolve()}")
