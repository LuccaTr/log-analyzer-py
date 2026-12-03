# log-analyzer-py

A Python command-line tool that reads an **Nginx access log** and prints a quick
summary for incident investigation: request count, 5xx error rate, p50/p95/p99
latency, top IPs and paths, and which paths fail the most.

No external dependencies (Python standard library only).

## Usage

```bash
python -m log_analyzer samples/access.log
```

```
=== Access log report ===
Requests:        500
Invalid lines:   1
Data sent:       1.26 MB
5xx error rate:  12.20%
Latency p50/p95/p99: 65ms / 468ms / 608ms

Status codes:
  200: 376
  ...

Paths with most 5xx:
      13  /login
  ...
```

More options:

```bash
# JSON output (pipe into jq or another script)
python -m log_analyzer samples/access.log --json

# read from stdin, e.g. only the most recent lines
tail -n 10000 /var/log/nginx/access.log | python -m log_analyzer -

# exit code 1 if the 5xx rate is above 5% (useful in cron jobs / alerts)
python -m log_analyzer access.log --max-error-rate 0.05
```

## Expected log format

Nginx `combined` format with `$request_time` at the end:

```nginx
log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                '$status $body_bytes_sent "$http_referer" '
                '"$http_user_agent" $request_time';
```

Lines without `$request_time` are accepted too (they're just left out of the latency stats).
Lines that don't match the format are counted as invalid and skipped.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

## Layout

```
log_analyzer/
├── parser.py   # regex + parsing each line into a LogEntry
├── stats.py    # counts, error rate and percentiles
└── cli.py      # argparse, text/JSON output and exit codes
samples/access.log   # generated sample log used in tests
```
