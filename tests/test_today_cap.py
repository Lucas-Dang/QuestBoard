# tests/test_today_cap.py
from typer.testing import CliRunner
import sqlite3
import os
import app as cli_app  # your Typer app
import db as dbmod

runner = CliRunner()

def _open_test_db(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_file = data_dir / "questboard_test.db"
    con = sqlite3.connect(str(db_file))
    return con

def _setup_isolated_app(tmp_path):
    # Monkey-patch app.open_db to use a temp DB file
    cli_app.open_db = lambda: _open_test_db(tmp_path)
    # Keep init_schema from your db module
    cli_app.init_schema = dbmod.init_schema
    # Fresh DB schema
    con = cli_app.open_db()
    cli_app.init_schema(con)
    con.close()

def test_today_cap_and_override(tmp_path):
    _setup_isolated_app(tmp_path)

    # Seed 4 tasks via CLI
    assert runner.invoke(cli_app.app, ["add", "A", "--type", "daily", "--estimate", "5"]).exit_code == 0
    assert runner.invoke(cli_app.app, ["add", "B", "--type", "daily", "--estimate", "10"]).exit_code == 0
    assert runner.invoke(cli_app.app, ["add", "C", "--type", "daily", "--estimate", "15"]).exit_code == 0
    assert runner.invoke(cli_app.app, ["add", "D", "--type", "one_off", "--estimate", "20"]).exit_code == 0

    # Before override → cap 3
    res1 = runner.invoke(cli_app.app, ["today"])
    assert res1.exit_code == 0
    assert "Today (cap 3)" in res1.stdout

    # Log one override → cap 4
    res2 = runner.invoke(cli_app.app, ["override"])
    assert res2.exit_code == 0
    res3 = runner.invoke(cli_app.app, ["today"])
    assert res3.exit_code == 0
    assert "Today (cap 4)" in res3.stdout
