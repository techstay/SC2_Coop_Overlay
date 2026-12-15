"""Utility functions to read StarCraft II dictionary CSV/TXT files."""

from __future__ import annotations

import csv
from pathlib import Path

DICTIONARIES_DIR = Path(__file__).resolve().parent


def csv_to_dictitems(filename: str | Path, *, header: int = 1) -> dict[str, str]:
    """Read a CSV and return a dictionary of {column1: column2} pairs."""
    with open(filename, newline="", encoding="ISO-8859-1") as fh:
        reader = csv.reader(fh)
        for _ in range(header):
            next(reader)
        return {row[0]: row[1] for row in reader if row}


def txt_to_iter(filename: str | Path, *, header: int = 0, factory=set):
    """Read a single-column text file into the requested collection type."""
    with open(filename, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        for _ in range(header):
            next(reader)
        return factory(row[0] for row in reader if row)


def csv_to_comastery_dict(filename: str | Path, *, header: int = 1) -> dict[str, list[str]]:
    """Read a CSV of commander and six masteries as {commander: [mastery1..6]}."""
    with open(filename, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        for _ in range(header):
            next(reader)
        return {row[0]: row[1:] for row in reader if row}


def get_file_path(file: str, subfolder: str = "") -> str:
    """Resolve a data file inside the dictionaries package directory."""
    return str(DICTIONARIES_DIR / file)
