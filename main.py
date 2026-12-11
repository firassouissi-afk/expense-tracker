"""Track expenses in SQLite from the command line."""

from __future__ import annotations

import argparse
import sqlite3
from datetime import date
from pathlib import Path


class ExpenseStore:
    """SQLite-backed expense records."""

    def __init__(self, path: Path):
        self.path = path
        with sqlite3.connect(path) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS expenses "
                "(id INTEGER PRIMARY KEY, spent_on TEXT NOT NULL, "
                "amount_cents INTEGER NOT NULL CHECK(amount_cents > 0), "
                "description TEXT NOT NULL)"
            )

    def add(self, amount: str, description: str, spent_on: str | None = None) -> None:
        """Insert a positive decimal amount and description."""
        cents = round(float(amount) * 100)
        if cents <= 0 or not description.strip():
            raise ValueError("Amount must be positive and description cannot be empty.")
        day = date.fromisoformat(spent_on).isoformat() if spent_on else date.today().isoformat()
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                "INSERT INTO expenses(spent_on, amount_cents, description) VALUES (?, ?, ?)",
                (day, cents, description.strip()),
            )

    def list(self) -> list[tuple[str, int, str]]:
        """Return expenses ordered by date, newest first."""
        with sqlite3.connect(self.path) as connection:
            return connection.execute(
                "SELECT spent_on, amount_cents, description FROM expenses "
                "ORDER BY spent_on DESC, id DESC"
            ).fetchall()

    def monthly_totals(self, month: str) -> dict[str, int]:
        """Aggregate expense cents by date for a YYYY-MM month."""
        date.fromisoformat(month + "-01")
        with sqlite3.connect(self.path) as connection:
            rows = connection.execute(
                "SELECT spent_on, SUM(amount_cents) FROM expenses "
                "WHERE substr(spent_on, 1, 7) = ? GROUP BY spent_on ORDER BY spent_on",
                (month,),
            ).fetchall()
        return {day: total for day, total in rows}


def main() -> None:
    """Run the expense-tracker CLI."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("expenses.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("amount")
    add.add_argument("description")
    listing = commands.add_parser("list")
    report = commands.add_parser("report")
    report.add_argument("month", help="month as YYYY-MM")
    args = parser.parse_args()
    store = ExpenseStore(args.db)
    try:
        if args.command == "add":
            store.add(args.amount, args.description)
            print("Expense saved.")
        elif args.command == "list":
            for day, cents, description in store.list():
                print(f"{day} ${cents / 100:.2f} {description}")
        else:
            totals = store.monthly_totals(args.month)
            for day, cents in totals.items():
                print(f"{day} ${cents / 100:.2f} {'#' * max(1, cents // 1000)}")
            print(f"Total: ${sum(totals.values()) / 100:.2f}")
    except (ValueError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
