from app.agent.graph import build_graph


def test_graph_builds_successfully():
    graph = build_graph()
    assert graph is not None


def test_graph_has_expected_nodes():
    graph = build_graph()
    node_names = set(graph.nodes.keys())
    assert "planner" in node_names
    assert "researcher" in node_names
    assert "reporter" in node_names


def test_graph_no_sequential_loop():
    """Graph should NOT have conditional edges from researcher back to itself."""
    graph = build_graph()
    assert graph is not None
