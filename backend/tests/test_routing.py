import pytest
from fastapi.testclient import TestClient
from app import app
from graph import build_graph
from router import OBJECTIVES, find_route

G = build_graph()

@pytest.mark.parametrize("objective", OBJECTIVES)
def test_astar_matches_dijkstra(objective):
    key = {"distance": "distance_m"}.get(objective, "eta_sec")
    for dst in G.nodes:
        a = find_route(G, "N0_0", dst, objective)
        d = find_route(G, "N0_0", dst, objective, use_astar=False)
        assert a[key] == pytest.approx(d[key])

def test_cheapest_avoids_tolls():
    assert find_route(G, "N0_0", "N4_4", "money")["toll_segments"] == 0

def test_straight_road_has_no_turn_penalty():
    a = find_route(G, "N0_0", "N0_4", turn_penalty=0)
    b = find_route(G, "N0_0", "N0_4", turn_penalty=100)
    assert a["eta_sec"] == b["eta_sec"]

def test_api_closure_and_unknown_node():
    c = TestClient(app)
    body = {"src": "N0_0", "dst": "N0_1", "closed_edges": [["N0_0", "N0_1"]]}
    assert len(c.post("/route", json=body).json()["path"]) > 2
    assert c.post("/route", json={"src": "X", "dst": "N0_1"}).status_code == 404
    assert c.get("/alternatives", params={"src": "N0_0", "dst": "N4_4"}).json()

def test_directions_merge_straight_segments():
    steps = find_route(G, "N0_0", "N0_4")["directions"]
    assert steps == ["Head east for 1200 m", "Arrive"]
