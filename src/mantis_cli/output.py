"""Rendering helpers: pretty tables by default, raw JSON with ``--json``."""

from __future__ import annotations

import json
from typing import Any, Sequence

from rich.console import Console
from rich.table import Table

console = Console()
err_console = Console(stderr=True)


def emit_json(data: Any) -> None:
    """Print ``data`` as indented JSON to stdout."""
    console.print_json(json.dumps(data, default=str))


def emit_table(rows: Sequence[dict[str, Any]], columns: Sequence[str],
               title: str | None = None) -> None:
    """Render a list of dicts as a table, showing only ``columns``."""
    table = Table(title=title, show_lines=False, header_style="bold cyan")
    for col in columns:
        table.add_column(col)
    for row in rows:
        table.add_row(*[_cell(row.get(col)) for col in columns])
    console.print(table)


def _cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, dict):
        # Mantis nests enums as {"id": .., "name": ..}; show the name.
        return str(value.get("name", value.get("id", value)))
    if isinstance(value, list):
        return ", ".join(_cell(v) for v in value)
    return str(value)


def error(message: str) -> None:
    """Print an error message to stderr in red."""
    err_console.print(f"[bold red]Error:[/] {message}")
