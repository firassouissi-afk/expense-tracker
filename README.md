# Expense Tracker

Record expenses in a local SQLite database and review entries or monthly totals from the command line.

## Features

- Add and list expenses
- Monthly totals and a text bar chart
- SQLite storage with parameterized queries

## Tech stack

Python 3.10+ standard library.

## Installation

```console
python -m pip install -r requirements.txt
```

## Usage

```console
python main.py add 12.50 lunch
python main.py list
python main.py report 2026-12
```

## How it works

Each expense is stored as integer cents with an ISO date in SQLite. Monthly reports aggregate values in SQL and render a simple terminal chart.

## Project structure

```text
main.py
tests/
```

## Running the tests

```console
python -m pytest
```

## Possible improvements

- Add category budgets and CSV import/export
- Add an optional matplotlib chart

## License (MIT)

See [LICENSE](LICENSE).
