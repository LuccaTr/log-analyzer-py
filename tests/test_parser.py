from log_analyzer.parser import parse_line, parse_lines

LINE = (
    '192.168.0.10 - - [03/Dec/2026:10:15:32 +0000] "GET /api/users?page=2 HTTP/1.1" '
    '200 512 "-" "curl/8.5.0" 0.123'
)


def test_parse_valid_line():
    e = parse_line(LINE)
    assert e is not None
    assert e.ip == "192.168.0.10"
    assert e.method == "GET"
    assert e.path == "/api/users"  # query string removed
    assert e.status == 200
    assert e.size == 512
    assert e.user_agent == "curl/8.5.0"
    assert e.request_time == 0.123
    assert e.time.hour == 10


def test_parse_line_without_request_time():
    line = LINE.rsplit(" ", 1)[0]
    e = parse_line(line)
    assert e is not None
    assert e.request_time is None


def test_parse_dash_size():
    e = parse_line(LINE.replace(" 512 ", " - "))
    assert e is not None and e.size == 0


def test_invalid_lines_are_counted():
    entries, invalid = parse_lines([LINE, "garbage", "", LINE])
    assert len(entries) == 2
    assert invalid == 1
