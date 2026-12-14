"""Tests for the graph file format and reader (core.graph)."""

from pathlib import Path

import networkx as nx
import pytest

from core.graph import Edge, Graph, GraphFormatError, parse_graph, read_graph

SAMPLES = Path(__file__).resolve().parent.parent / "data" / "samples"


# ---------- valid input ----------


def test_basic_graph():
    g = parse_graph("3 2\n0 1 5\n1 2 7\n")
    assert (g.n, g.m) == (3, 2)
    assert g.edges == [Edge(0, 1, 5), Edge(1, 2, 7)]
    assert g.adj == [[(1, 5)], [(2, 7)], []]


def test_comments_and_blank_lines_ignored():
    text = "# a comment\n\n3 1\n   # indented comment\n\n0 2 1\n"
    g = parse_graph(text)
    assert (g.n, g.m) == (3, 1)


def test_extra_whitespace_and_crlf():
    g = parse_graph("2   1\r\n\t0  1   4\r\n")
    assert g.edges == [Edge(0, 1, 4)]


def test_weights_int_decimal_negative_scientific():
    g = parse_graph("2 4\n0 1 3\n0 1 2.5\n1 0 -4\n1 0 1e2\n")
    weights = [e.w for e in g.edges]
    assert weights == [3, 2.5, -4, 100.0]
    assert isinstance(weights[0], int) and isinstance(weights[1], float)


def test_single_vertex_no_edges():
    g = parse_graph("1 0\n")
    assert (g.n, g.m) == (1, 0)
    assert g.adj == [[]]


def test_zero_weight_self_loop_and_parallel_edges_allowed():
    g = parse_graph("2 4\n0 0 0\n0 1 3\n0 1 3\n1 1 -1\n")
    assert g.m == 4
    assert g.adj[0] == [(0, 0), (1, 3), (1, 3)]


def test_has_negative_weight():
    assert not parse_graph("2 1\n0 1 0\n").has_negative_weight()
    assert parse_graph("2 1\n0 1 -0.5\n").has_negative_weight()


def test_graph_constructor_validates():
    with pytest.raises(ValueError):
        Graph(0)
    with pytest.raises(ValueError):
        Graph(2, [Edge(0, 2, 1)])


# ---------- sample files ----------


@pytest.mark.parametrize(
    "name, n, m, negative",
    [
        ("small.txt", 5, 7, False),
        ("negative_edges.txt", 4, 5, True),
        ("negative_cycle.txt", 4, 4, True),
    ],
)
def test_sample_files_load(name, n, m, negative):
    g = read_graph(SAMPLES / name)
    assert (g.n, g.m, g.has_negative_weight()) == (n, m, negative)


def _to_networkx(g: Graph) -> nx.MultiDiGraph:
    h = nx.MultiDiGraph()
    h.add_nodes_from(range(g.n))
    h.add_weighted_edges_from((e.u, e.v, e.w) for e in g.edges)
    return h


def test_sample_expected_distances_match_networkx():
    """The distances written in the sample files' comments are correct (NetworkX as reference)."""
    small = nx.single_source_dijkstra_path_length(_to_networkx(read_graph(SAMPLES / "small.txt")), 0)
    assert [small[v] for v in range(5)] == [0, 3, 1, 4, 6]

    neg = nx.single_source_bellman_ford_path_length(
        _to_networkx(read_graph(SAMPLES / "negative_edges.txt")), 0
    )
    assert [neg[v] for v in range(4)] == [0, 2, 4, -1]

    assert nx.negative_edge_cycle(_to_networkx(read_graph(SAMPLES / "negative_cycle.txt")))


def test_read_missing_file():
    with pytest.raises(FileNotFoundError):
        read_graph(SAMPLES / "does_not_exist.txt")


# ---------- malformed input: clear errors with line numbers ----------


@pytest.mark.parametrize(
    "text, line, fragment",
    [
        ("", None, "empty"),
        ("# only a comment\n\n", None, "empty"),
        ("3\n", 1, "2 numbers"),
        ("3 1 7\n0 1 1\n", 1, "2 numbers"),
        ("x 1\n0 1 1\n", 1, "vertex count must be a whole number"),
        ("3 1.5\n0 1 1\n", 1, "edge count must be a whole number"),
        ("0 0\n", 1, "at least 1"),
        ("3 -1\n", 1, "can't be negative"),
        ("3 2\n0 1 1\n", None, "header says 2 edges but the file has 1"),
        ("3 1\n0 1 1\n1 2 1\n", 3, "header says 1 edges but the file has 2"),
        ("3 1\n0 1\n", 2, "3 values"),
        ("3 1\n0 1 1 9\n", 2, "3 values"),
        ("3 1\n0 a 1\n", 2, "'to' vertex must be a whole number"),
        ("3 1\n0.0 1 1\n", 2, "'from' vertex must be a whole number"),
        ("3 1\n0 3 1\n", 2, "vertex 3 is out of range"),
        ("3 1\n-1 2 1\n", 2, "vertex -1 is out of range"),
        ("3 1\n0 1 abc\n", 2, "weight must be a number"),
        ("3 1\n0 1 inf\n", 2, "finite"),
        ("3 1\n0 1 nan\n", 2, "finite"),
        ("# header next\n\n3 1\n\n0 9 1\n", 5, "out of range"),
    ],
)
def test_malformed_input(text, line, fragment):
    with pytest.raises(GraphFormatError) as info:
        parse_graph(text)
    assert info.value.line == line
    assert fragment in str(info.value)
    if line is not None:
        assert str(info.value).startswith(f"line {line}:")
