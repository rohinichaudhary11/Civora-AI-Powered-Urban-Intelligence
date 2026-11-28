from app.agentic import build_investigation_graph

def test_investigation_graph_waits_for_approval():
    result = build_investigation_graph().invoke({"approved": False})
    assert result["status"] == "awaiting_approval"

def test_investigation_graph_can_complete():
    result = build_investigation_graph().invoke({"approved": True})
    assert result["status"] == "approved"
