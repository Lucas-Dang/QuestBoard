# main.py — tiny launcher so you see output
import safety  # keep network OFF
from db import open_db, init_schema, DB_PATH
from rich import print

def main():
    con = open_db()
    init_schema(con)
    print(f"[bold green]Questboard ready[/bold green] → DB at [cyan]{DB_PATH.resolve()}[/cyan]")

if __name__ == "__main__":
    main()
    # Run the main function
    # This is the entry point of the application