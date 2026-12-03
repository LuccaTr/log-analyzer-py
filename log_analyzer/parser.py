"""Parse lines of an Nginx access log.

Expected format (Nginx "combined" plus request time at the end):

    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" $request_time';
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime

LINE_RE = re.compile(
    r"(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "
    r'"(?P<method>[A-Z]+) (?P<path>\S+) [^"]*" '
    r"(?P<status>\d{3}) (?P<size>\d+|-) "
    r'"[^"]*" "(?P<agent>[^"]*)"'
    r"(?: (?P<rt>\d+(?:\.\d+)?))?"
)

TIME_FORMAT = "%d/%b/%Y:%H:%M:%S %z"


@dataclass(frozen=True)
class LogEntry:
    ip: str
    time: datetime
    method: str
    path: str
    status: int
    size: int
    user_agent: str
    request_time: float | None  # seconds


def parse_line(line: str) -> LogEntry | None:
    """Parse one log line. Returns None if the line doesn't match the format."""
    match = LINE_RE.match(line.strip())
    if not match:
        return None
    g = match.groupdict()
    return LogEntry(
        ip=g["ip"],
        time=datetime.strptime(g["time"], TIME_FORMAT),
        method=g["method"],
        path=g["path"].split("?", 1)[0],  # ignore query string
        status=int(g["status"]),
        size=0 if g["size"] == "-" else int(g["size"]),
        user_agent=g["agent"],
        request_time=float(g["rt"]) if g["rt"] else None,
    )


def parse_lines(lines: Iterable[str]) -> tuple[list[LogEntry], int]:
    """Parse many lines. Returns (entries, number_of_invalid_lines)."""
    entries: list[LogEntry] = []
    invalid = 0
    for line in lines:
        if not line.strip():
            continue
        entry = parse_line(line)
        if entry is None:
            invalid += 1
        else:
            entries.append(entry)
    return entries, invalid


def read_file(path: str) -> Iterator[str]:
    """Yield lines from a file without loading it all into memory."""
    with open(path, encoding="utf-8", errors="replace") as f:
        yield from f
