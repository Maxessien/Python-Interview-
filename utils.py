import os
import random
import statistics
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Union

from models import Analysis, Data


class _ColorTableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_tbody = False
        self.in_row = False
        self.current_cell: Optional[List[str]] = None
        self.cells: List[str] = []
        self.data: Data = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        if tag == "tbody":
            self.in_tbody = True
        elif tag == "tr" and self.in_tbody:
            self.in_row = True
            self.cells = []
        elif tag == "td" and self.in_row:
            self.current_cell = []

    def handle_data(self, data: str) -> None:
        if self.current_cell is not None:
            self.current_cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "td" and self.current_cell is not None:
            self.cells.append("".join(self.current_cell).strip())
            self.current_cell = None
        elif tag == "tr" and self.in_row:
            self._add_row()
            self.in_row = False
        elif tag == "tbody":
            self.in_tbody = False

    def _add_row(self) -> None:
        if len(self.cells) < 2:
            return

        day = self.cells[0].upper()
        colors = [color.strip().upper() for color in self.cells[1].split(",")]
        frequencies = Counter(color for color in colors if color)
        if not day or not frequencies:
            raise ValueError("Each table row must include a day and at least one color")
        if day in self.data:
            raise ValueError("Duplicate day in color table: {}".format(day))
        self.data[day] = dict(frequencies)


def parse_html(source: str) -> Data:
    parser = _ColorTableParser()
    parser.feed(source)
    if not parser.data:
        raise ValueError("No color data rows found in the HTML document")
    return parser.data


def parse_html_file(path: Union[str, Path]) -> Data:
    return parse_html(Path(path).read_text(encoding="utf-8"))


def analyze_data(data: Data) -> Analysis:
    frequencies = Counter()
    for day, colors in data.items():
        if any(count < 0 for count in colors.values()):
            raise ValueError("Color frequencies cannot be negative ({})".format(day))
        frequencies.update(colors)

    total_items = sum(frequencies.values())
    if total_items == 0:
        raise ValueError("At least one color occurrence is required")

    values = list(frequencies.values())
    mean_frequency = statistics.mean(values)
    median_frequency = statistics.median(values)
    maximum_frequency = max(values)

    return {
        "frequencies": dict(sorted(frequencies.items())),
        "total_items": total_items,
        "mean_frequency": mean_frequency,
        "mean_colors": sorted(
            color for color, count in frequencies.items() if count == mean_frequency
        ),
        "mode_colors": sorted(
            color for color, count in frequencies.items() if count == maximum_frequency
        ),
        "median_frequency": median_frequency,
        "median_colors": sorted(
            color for color, count in frequencies.items() if count == median_frequency
        ),
        "variance": statistics.pvariance(values),
        "red_probability": frequencies.get("RED", 0) / total_items,
    }


def recursive_search(numbers: Sequence[int], target: int, index: int = 0) -> Optional[int]:
    if index < 0:
        raise ValueError("Search index cannot be negative")
    if index >= len(numbers):
        return None
    if numbers[index] == target:
        return index
    return recursive_search(numbers, target, index + 1)


def random_binary_conversion() -> tuple[str, int]:
    binary = "".join(str(random.randint(0, 1)) for _ in range(4))
    return binary, int(binary, 2)


def fibonacci_sum(count: int = 50) -> int:
    if count < 0:
        raise ValueError("Fibonacci term count cannot be negative")
    first, second = 0, 1
    total = 0
    for _ in range(count):
        total += first
        first, second = second, first + second
    return total


def postgres_connection_settings(
    environ: Optional[Dict[str, str]] = None,
) -> Optional[Dict[str, str]]:
    environment = os.environ if environ is None else environ
    database_url = environment.get("DATABASE_URL")
    if database_url:
        return {"dsn": database_url}

    required = ("PGHOST", "PGDATABASE", "PGUSER", "PGPASSWORD")
    supplied = [key for key in required if environment.get(key)]
    if not supplied:
        return None

    missing = [key for key in required if not environment.get(key)]
    if missing:
        raise ValueError(
            "Incomplete PostgreSQL configuration; missing {}".format(", ".join(missing))
        )

    settings = {
        "host": environment["PGHOST"],
        "dbname": environment["PGDATABASE"],
        "user": environment["PGUSER"],
        "password": environment["PGPASSWORD"],
    }
    if environment.get("PGPORT"):
        settings["port"] = environment["PGPORT"]
    return settings


def save_frequencies_to_postgres(data: Data, settings: Dict[str, str]) -> None:
    try:
        import psycopg2
    except ImportError as error:
        raise RuntimeError(
            "PostgreSQL storage requires psycopg2-binary; install it with "
            "`python -m pip install psycopg2-binary`"
        ) from error

    if "dsn" in settings:
        connection = psycopg2.connect(settings["dsn"])
    else:
        connection = psycopg2.connect(**settings)

    rows = [
        (day, color, frequency)
        for day, colors in data.items()
        for color, frequency in colors.items()
    ]
    try:
        with connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS color_frequencies (
                        day TEXT NOT NULL,
                        color TEXT NOT NULL,
                        frequency INTEGER NOT NULL CHECK (frequency >= 0),
                        PRIMARY KEY (day, color)
                    )
                    """
                )
                cursor.execute("DELETE FROM color_frequencies")
                cursor.executemany(
                    """
                    INSERT INTO color_frequencies (day, color, frequency)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (day, color)
                    DO UPDATE SET frequency = EXCLUDED.frequency
                    """,
                    rows,
                )
    finally:
        connection.close()
