"""Skeleton wiring: the API health check and the CLI entry point."""

from pathlib import Path

import pytest

from api.index import app
from cli.run_algorithm import main

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


def test_health_endpoint():
    response = app.test_client().get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_cli_accepts_standard_form(capsys):
    assert main(["--algorithm", "dijkstra-heap", "--input", str(SAMPLES / "small.txt")]) == 0
    out = capsys.readouterr().out
    assert "dijkstra-heap" in out
    assert "5 vertices, 7 edges" in out
    assert "Source:    0" in out


def test_cli_rejects_unknown_algorithm():
    with pytest.raises(SystemExit):
        main(["--algorithm", "bfs", "--input", str(SAMPLES / "small.txt")])


def test_cli_missing_file(capsys):
    assert main(["--algorithm", "bellman-ford", "--input", "no_such_file.txt"]) == 1
    assert "not found" in capsys.readouterr().err


def test_cli_source_out_of_range(capsys):
    args = ["--algorithm", "bellman-ford", "--input", str(SAMPLES / "small.txt"), "--source", "9"]
    assert main(args) == 1
    assert "out of range" in capsys.readouterr().err


def test_cli_malformed_file(tmp_path, capsys):
    bad = tmp_path / "bad.txt"
    bad.write_text("3 1\n0 5 2\n")
    assert main(["--algorithm", "dijkstra-array", "--input", str(bad)]) == 1
    assert "line 2" in capsys.readouterr().err
