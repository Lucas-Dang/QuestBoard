# tests/test_antigrind.py
from typer.testing import CliRunner
import sqlite3
import app as cli_app
import db as dbmod

runner = CliRunner()

def _open_test_db(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_file = data_dir / "questboard_test.db"
    return sqlite3.connect(str(db_file))

def _setup_isolated_app(tmp_path):
    # Use a temp DB for this test run
    cli_app.open_db = lambda: _open_test_db(tmp_path)
    cli_app.init_schema = dbmod.init_schema
    con = cli_app.open_db()
    cli_app.init_schema(con)
    con.close()

def _get_task_id_by_title(con, title: str) -> int:
    cur = con.cursor()
    cur.execute("SELECT id FROM tasks WHERE title=? ORDER BY id DESC LIMIT 1", (title,))
    row = cur.fetchone()
    assert row, "Task not found"
    return int(row[0])

def _last_progress(con):
    cur = con.cursor()
    cur.execute("SELECT action, delta_xp, delta_coins FROM progress_log ORDER BY id DESC LIMIT 1")
    return cur.fetchone()  # (action, delta_xp, delta_coins)

def test_tiny_task_under_5min_awards_zero_xp(tmp_path):
    _setup_isolated_app(tmp_path)

    # Add a tiny 3-minute task
    r1 = runner.invoke(cli_app.app, ["add", "Tiny Task", "--type", "one_off", "--estimate", "3"])
    assert r1.exit_code == 0

    # Find its id
    con = cli_app.open_db()
    task_id = _get_task_id_by_title(con, "Tiny Task")
    con.close()

    # Complete it
    r2 = runner.invoke(cli_app.app, ["do", str(task_id)])
    assert r2.exit_code == 0

    # Check progress_log: should log complete with 0 XP because estimate < 5
    con = cli_app.open_db()
    action, delta_xp, delta_coins = _last_progress(con)
    con.close()

    assert action in ("complete", "done", "do"), "Expected a completion log entry"
    assert int(delta_xp) == 0, "Anti-grind rule: estimate <5m must give 0 XP"
