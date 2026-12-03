"""Compute summary statistics from parsed log entries."""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field

from .parser import LogEntry


def percentile(values: list[float], p: float) -> float:
    """Return the p-th percentile (0-100) using the nearest-rank method."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


@dataclass
class Report:
    total_requests: int = 0
    invalid_lines: int = 0
    status_counts: dict[int, int] = field(default_factory=dict)
    error_rate: float = 0.0  # share of 5xx responses (0-1)
    top_ips: list[tuple[str, int]] = field(default_factory=list)
    top_paths: list[tuple[str, int]] = field(default_factory=list)
    top_error_paths: list[tuple[str, int]] = field(default_factory=list)
    latency_p50: float = 0.0
    latency_p95: float = 0.0
    latency_p99: float = 0.0
    total_bytes: int = 0


def build_report(entries: list[LogEntry], invalid_lines: int = 0, top: int = 5) -> Report:
    status = Counter(e.status for e in entries)
    errors_5xx = sum(c for s, c in status.items() if s >= 500)
    latencies = [e.request_time for e in entries if e.request_time is not None]

    return Report(
        total_requests=len(entries),
        invalid_lines=invalid_lines,
        status_counts=dict(sorted(status.items())),
        error_rate=errors_5xx / len(entries) if entries else 0.0,
        top_ips=Counter(e.ip for e in entries).most_common(top),
        top_paths=Counter(e.path for e in entries).most_common(top),
        top_error_paths=Counter(e.path for e in entries if e.status >= 500).most_common(top),
        latency_p50=percentile(latencies, 50),
        latency_p95=percentile(latencies, 95),
        latency_p99=percentile(latencies, 99),
        total_bytes=sum(e.size for e in entries),
    )
