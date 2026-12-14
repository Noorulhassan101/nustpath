"""The API health check and the command-line program."""

from pathlib import Path

import pytest

from api.index import app
from cli.run_algorithm import NEGATIVE_WARNING, main

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


def run(capsys, *args):
    code = main(list(args))
    out = capsys.readouterr()
    return code, out.out, out.err


def test_health_endpoint():
    response = app.test_client().get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"


@pytest.mark.parametrize("algorithm", ["dijkstra-heap", "dijkstra-array", "bellman-ford"])
def test_cli_prints_full_results(capsys, algorithm):
    code, out, _ = run(capsys, "--algorithm", algorithm, "--input", str(SAMPLES / "small.txt"))
    assert code == 0
    assert f"Algorithm:  {algorithm}" in out
    assert "(5 vertices, 7 edges)" in out
    assert "Source:     0" in out
    assert "Time:" in out and " ms" in out
    assert "Operations: relaxations=" in out or "scans=" in out
    assert "     4         6  0 -> 2 -> 1 -> 3 -> 4" in out
    assert "Reachable:  5 of 5 vertices" in out
    assert NEGATIVE_WARNING not in out


def test_cli_other_source_and_unreachable(capsys, tmp_path):
    f = tmp_path / "g.txt"
    f.write_text("4 2\n0 1 5\n2 3 1.5\n")
    _, out, _ = run(capsys, "--algorithm", "dijkstra-array", "--input", str(f), "--source", "2")
    assert "     0       inf  -" in out
    assert "     3       1.5  2 -> 3" in out
    assert "Reachable:  2 of 4 vertices" in out


@pytest.mark.parametrize("algorithm", ["dijkstra-heap", "dijkstra-array"])
def test_cli_warns_dijkstra_on_negative_weights(capsys, algorithm):
    code, out, _ = run(capsys, "--algorithm", algorithm, "--input", str(SAMPLES / "dijkstra_fails.txt"))
    assert code == 0
    assert out.startswith(NEGATIVE_WARNING)


def test_cli_bellman_ford_no_warning_on_negative_weights(capsys):
    _, out, _ = run(capsys, "--algorithm", "bellman-ford", "--input", str(SAMPLES / "dijkstra_fails.txt"))
    assert NEGATIVE_WARNING not in out
    assert "     3        -3" in out


def test_cli_reports_negative_cycle(capsys):
    code, out, _ = run(capsys, "--algorithm", "bellman-ford", "--input", str(SAMPLES / "negative_cycle.txt"))
    assert code == 0
    assert "Negative cycle detected:" in out
    assert "Vertex" not in out  # no distance table when shortest paths are undefined


def test_cli_dijkstra_on_negative_cycle_does_not_crash(capsys):
    code, out, _ = run(capsys, "--algorithm", "dijkstra-heap", "--input", str(SAMPLES / "negative_cycle.txt"))
    assert code == 0
    assert "no valid route" in out


def test_cli_large_graph_prints_summary_unless_all(capsys, tmp_path):
    f = tmp_path / "path.txt"
    n = 30
    f.write_text(f"{n} {n - 1}\n" + "".join(f"{i} {i + 1} 2\n" for i in range(n - 1)))
    _, out, _ = run(capsys, "--algorithm", "dijkstra-heap", "--input", str(f))
    assert "Vertex" not in out
    assert "Farthest:   vertex 29 (distance 58, 29 hops)" in out
    _, out, _ = run(capsys, "--algorithm", "dijkstra-heap", "--input", str(f), "--all")
    assert "Vertex" in out and "Farthest" not in out


def test_cli_rejects_unknown_algorithm():
    with pytest.raises(SystemExit):
        main(["--algorithm", "bfs", "--input", str(SAMPLES / "small.txt")])


def test_cli_missing_file(capsys):
    code, _, err = run(capsys, "--algorithm", "bellman-ford", "--input", "no_such_file.txt")
    assert code == 1 and "not found" in err


def test_cli_source_out_of_range(capsys):
    code, _, err = run(
        capsys, "--algorithm", "bellman-ford", "--input", str(SAMPLES / "small.txt"), "--source", "9"
    )
    assert code == 1 and "out of range" in err


def test_cli_malformed_file(capsys, tmp_path):
    bad = tmp_path / "bad.txt"
    bad.write_text("3 1\n0 5 2\n")
    code, _, err = run(capsys, "--algorithm", "dijkstra-array", "--input", str(bad))
    assert code == 1 and "line 2" in err
