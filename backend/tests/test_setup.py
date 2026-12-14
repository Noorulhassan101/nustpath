"""Placeholder tests: check the skeleton is wired up. Real algorithm tests come later."""

import pytest

from api.index import app
from cli.run_algorithm import main


def test_health_endpoint():
    response = app.test_client().get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


def test_cli_accepts_standard_form(capsys):
    assert main(["--algorithm", "dijkstra-heap", "--input", "graph.txt"]) == 0
    out = capsys.readouterr().out
    assert "dijkstra-heap" in out
    assert "Source:    0" in out


def test_cli_rejects_unknown_algorithm():
    with pytest.raises(SystemExit):
        main(["--algorithm", "bfs", "--input", "graph.txt"])
