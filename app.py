# app.py — tiny CLI (Typer) with add + today (cap=3) + snooze + do
import typer
from rich.table import Table
from rich.console import Console
from db import open_db, init_schema, now_iso
from game import award_xp, award_coins
from datetime import datetime, timezone

def today_date_str():
    # local date YYYY-MM-DD (SQLite uses localtime in our queries below)
    return datetime.now().strftime("%Y-%m-%d")

def overrides_today(con) -> int:
    cur = con.cursor()
    cur.execute(
        """
        SELECT COUNT(*) FROM progress_log
        WHERE action = 'override'
          AND date(at) = date('now','localtime')
        """
    )
    (count,) = cur.fetchone()
    return int(count)

app = typer.Typer(help="Questboard CLI (MVP)")
console = Console()

def _conn():
    con = open_db()
    init_schema(con)
    return con

@app.command()
def add(title: str, type: str = typer.Option("daily"), estimate: int = typer.Option(0)):
    """Fast capture"""
    con = _conn()
    cur = con.cursor()
    cur.execute(
        """INSERT INTO tasks(title, type, state, estimate_min, created_at, updated_at)
           VALUES(?,?,?,?,?,?)""",
        (title, type, "active", estimate, now_iso(), now_iso()),
    )
    con.commit()
    console.print(f"[bold green]Added[/bold green]: {title} ({type})")

@app.command()
def today():
    con = _conn()
    cap = 3 + overrides_today(con)  # each override adds +1 to cap today

    cur = con.cursor()
    cur.execute(
        """
        SELECT id, title, type, estimate_min
        FROM tasks
        WHERE state='active'
        ORDER BY created_at ASC
        LIMIT ?
        """,
        (cap,),
    )
    rows = cur.fetchall()

    from rich.console import Console
    from rich.table import Table
    console = Console()
    table = Table(title=f"Today (cap {cap})")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Type")
    table.add_column("Est (min)", justify="right")
    for r in rows:
        table.add_row(str(r[0]), r[1], r[2], str(r[3] or 0))
    console.print(table)

    if cap > 3:
        console.print(f"[bold yellow]Override active: +{cap-3}[/bold yellow]")
    else:
        console.print("[dim]Tip: use 'python app.py override' to add one more[/dim]")


@app.command()
def snooze(task_id: int, note: str = typer.Option("", help="why snooze?")):
    """Snooze a task (state -> snoozed) and log it."""
    con = _conn()
    cur = con.cursor()
    cur.execute("SELECT id, state FROM tasks WHERE id=?", (task_id,))
    row = cur.fetchone()
    if not row:
        console.print(f"[red]No task with id {task_id}[/red]")
        return
    _id, t_state = row
    if t_state != "active":
        console.print(f"[yellow]Task {task_id} is not active (state={t_state})[/yellow]")
        return
    cur.execute("UPDATE tasks SET state='snoozed', updated_at=? WHERE id=?",
                (now_iso(), task_id))
    import json
    meta = json.dumps({"note": note})
    cur.execute(
        "INSERT INTO progress_log(task_id, action, at, delta_xp, delta_coins, meta_json) VALUES(?,?,?,?,?,?)",
        (task_id, "snooze", now_iso(), 0, 0, meta),
    )
    con.commit()
    console.print(f"[cyan]Snoozed[/cyan] task {task_id}")

@app.command()
def do(task_id: int, difficulty: str = typer.Option("normal")):
    """
    Complete a task -> awards XP & coins, logs progress, marks completed.
    difficulty: easy | normal | hard | boss
    """
    con = _conn()
    cur = con.cursor()

    # fetch task
    cur.execute("SELECT id, type, state, estimate_min FROM tasks WHERE id=?", (task_id,))
    row = cur.fetchone()
    if not row:
        console.print(f"[red]No task with id {task_id}[/red]")
        return
    _id, t_type, t_state, estimate = row
    if t_state != "active":
        console.print(f"[yellow]Task {task_id} is not active (state={t_state})[/yellow]")
        return

    # tiny-done-today count (for anti-grind)
    cur.execute("""
        SELECT COUNT(*)
        FROM progress_log
        WHERE action='complete'
          AND json_extract(meta_json,'$.estimate_min') <= 10
          AND substr(at,1,10) = substr(?,1,10)
    """, (now_iso(),))
    tiny_done_today = cur.fetchone()[0]

    streak_days = 0  # real streaks later

    # awards
    xp = award_xp(t_type, difficulty, estimate or 0, tiny_done_today, streak_days)
    coins = award_coins(t_type, difficulty, streak_days)

    # mark completed
    cur.execute("UPDATE tasks SET state='completed', updated_at=? WHERE id=?",
                (now_iso(), task_id))

    # wallet + log
    cur.execute("UPDATE wallet SET coins = COALESCE(coins,0) + ? WHERE id=1", (coins,))
    import json
    meta = json.dumps({"difficulty": difficulty, "estimate_min": estimate or 0})
    cur.execute("""
        INSERT INTO progress_log(task_id, action, at, delta_xp, delta_coins, meta_json)
        VALUES(?,?,?,?,?,?)
    """, (task_id, "complete", now_iso(), xp, coins, meta))

    con.commit()
    console.print(f"[bold green]Completed[/bold green] task {task_id} • +{xp} XP, +{coins} coins")

@app.command()
def fail(task_id: int, note: str = typer.Option("", help="why fail?")):
    """Mark a task as failed and log it"""
    con = _conn()
    cur = con.cursor()
    cur.execute("SELECT id, state FROM tasks WHERE id=?", (task_id,))
    row = cur.fetchone()
    if not row:
        console.print(f"[red]No task with id {task_id}[/red]")
        return
    _id, t_state = row
    if t_state != "active":
        console.print(f"[yellow]Task {task_id} is not active (state={t_state})[/yellow]")
        return

    # mark failed
    cur.execute(
        "UPDATE tasks SET state='failed', updated_at=? WHERE id=?",
        (now_iso(), task_id),
    )

    import json
    meta = json.dumps({"note": note})
    cur.execute(
        "INSERT INTO progress_log(task_id, action, at, delta_xp, delta_coins, meta_json) VALUES(?,?,?,?,?,?)",
        (task_id, "fail", now_iso(), 0, 0, meta),
    )
    con.commit()
    console.print(f"[red]Failed[/red] task {task_id}")

@app.command()
def list(all: bool = typer.Option(False, "--all", help="Show all tasks, not just active")):
    """
    List tasks.
    By default shows only active tasks. Use --all to include completed/failed/snoozed.
    """
    con = _conn()
    cur = con.cursor()

    if all:
        cur.execute(
            """SELECT id, title, type, state, estimate_min, created_at
               FROM tasks
               ORDER BY created_at DESC"""
        )
    else:
        cur.execute(
            """SELECT id, title, type, state, estimate_min, created_at
               FROM tasks
               WHERE state='active'
               ORDER BY created_at ASC"""
        )

    rows = cur.fetchall()
    table = Table(title="Tasks")
    for col in ["id", "title", "type", "state", "est(min)", "created"]:
        table.add_column(col)

    for r in rows:
        table.add_row(*[str(x) for x in r])

    console.print(table)
    if not rows:
        console.print("[yellow]No tasks found.[/yellow]")

@app.command()
def history(limit: int = typer.Option(20, help="How many recent events to show")):
    """
    Show recent actions from progress_log (complete/snooze/fail/override).
    """
    con = _conn()
    cur = con.cursor()
    cur.execute(
        """
        SELECT id, task_id, action, at, COALESCE(delta_xp,0), COALESCE(delta_coins,0)
        FROM progress_log
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    )
    rows = cur.fetchall()

    table = Table(title=f"Recent history (last {limit})")
    for col in ["log_id", "task_id", "action", "at", "ΔXP", "Δcoins"]:
        table.add_column(col)

    for r in rows:
        # r = (id, task_id, action, at, delta_xp, delta_coins)
        table.add_row(*[str(x) for x in r])

    console.print(table)

@app.command()
def override(note: str = typer.Option("", help="Optional reason")):
    """Add one extra slot to Today's cap (logged)."""
    con = _conn()
    cur = con.cursor()
    cur.execute(
        """
        INSERT INTO progress_log(task_id, action, at, delta_xp, delta_coins, meta_json)
        VALUES(?,?,?,?,?,?)
        """,
        (None, "override", now_iso(), 0, 0, note or "{}"),
    )
    con.commit()
    console.print("[bold green]Override logged[/bold green]: Today cap +1 (today only)")

if __name__ == "__main__":
    app()
