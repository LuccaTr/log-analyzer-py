from datetime import datetime, timezone

from log_analyzer.parser import LogEntry
from log_analyzer.stats import build_report, percentile


def entry(ip="1.1.1.1", path="/", status=200, rt=0.1, size=100):
    return LogEntry(ip, datetime.now(timezone.utc), "GET", path, status, size, "ua", rt)


def test_percentile():
    values = [float(v) for v in range(1, 101)]
    assert percentile(values, 50) == 50
    assert percentile(values, 95) == 95
    assert percentile(values, 100) == 100
    assert percentile([], 95) == 0


def test_report():
    entries = [
        entry(ip="a", path="/x", status=200),
        entry(ip="a", path="/x", status=500),
        entry(ip="b", path="/y", status=404),
        entry(ip="a", path="/x", status=503, rt=None),
    ]
    r = build_report(entries, invalid_lines=2)
    assert r.total_requests == 4
    assert r.invalid_lines == 2
    assert r.status_counts == {200: 1, 404: 1, 500: 1, 503: 1}
    assert r.error_rate == 0.5
    assert r.top_ips[0] == ("a", 3)
    assert r.top_error_paths == [("/x", 2)]
    assert r.total_bytes == 400


def test_empty_report():
    r = build_report([])
    assert r.total_requests == 0
    assert r.error_rate == 0
