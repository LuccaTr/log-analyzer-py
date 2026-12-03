from pathlib import Path

from log_analyzer.cli import main

SAMPLE = Path(__file__).parent.parent / "samples" / "access.log"


def test_cli_text(capsys):
    assert main([str(SAMPLE)]) == 0
    out = capsys.readouterr().out
    assert "Access log report" in out
    assert "Status codes" in out


def test_cli_json(capsys):
    assert main([str(SAMPLE), "--json"]) == 0
    assert '"total_requests"' in capsys.readouterr().out


def test_cli_alert_threshold():
    assert main([str(SAMPLE), "--max-error-rate", "0"]) == 1


def test_cli_missing_file():
    assert main(["does-not-exist.log"]) == 2
