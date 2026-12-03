"""Command line interface: python -m log_analyzer access.log"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from .parser import parse_lines, read_file
from .stats import Report, build_report


def format_text(r: Report) -> str:
    lines = [
        "=== Access log report ===",
        f"Requests:        {r.total_requests}",
        f"Invalid lines:   {r.invalid_lines}",
        f"Data sent:       {r.total_bytes / 1024 / 1024:.2f} MB",
        f"5xx error rate:  {r.error_rate:.2%}",
        (
            f"Latency p50/p95/p99: {r.latency_p50 * 1000:.0f}ms / "
            f"{r.latency_p95 * 1000:.0f}ms / {r.latency_p99 * 1000:.0f}ms"
        ),
        "",
        "Status codes:",
    ]
    lines += [f"  {code}: {count}" for code, count in r.status_counts.items()]
    for title, items in (
        ("Top IPs", r.top_ips),
        ("Top paths", r.top_paths),
        ("Paths with most 5xx", r.top_error_paths),
    ):
        lines += ["", f"{title}:"]
        lines += [f"  {count:>6}  {name}" for name, count in items] or ["  (none)"]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Summarize an Nginx access log.")
    ap.add_argument("logfile", help="path to the access log ('-' reads from stdin)")
    ap.add_argument("--top", type=int, default=5, help="how many items in each ranking")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument(
        "--max-error-rate",
        type=float,
        help="exit with code 1 if the 5xx rate is above this value (e.g. 0.05)",
    )
    args = ap.parse_args(argv)

    lines = sys.stdin if args.logfile == "-" else read_file(args.logfile)
    try:
        entries, invalid = parse_lines(lines)
    except FileNotFoundError:
        print(f"error: file not found: {args.logfile}", file=sys.stderr)
        return 2

    report = build_report(entries, invalid, top=args.top)
    print(json.dumps(asdict(report), indent=2) if args.json else format_text(report))

    if args.max_error_rate is not None and report.error_rate > args.max_error_rate:
        print(
            f"\nALERT: 5xx rate {report.error_rate:.2%} is above {args.max_error_rate:.2%}",
            file=sys.stderr,
        )
        return 1
    return 0
