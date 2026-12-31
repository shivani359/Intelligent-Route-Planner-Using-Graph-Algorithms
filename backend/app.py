import networkx as nx
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from graph import build_graph
from router import OBJECTIVES, alternatives, find_route

app = FastAPI(title="Intelligent Route Planner")
BASE = build_graph()

class RouteRequest(BaseModel):
    src: str
    dst: str
    objective: str = "time"
    turn_penalty: float = Field(10, ge=0)
    alpha: float = Field(1.0, ge=1)
    beta: float = Field(0.2, ge=0)
    gamma: float = Field(5.0, ge=0)
    traffic_edges: list[tuple[str, str]] = []
    closed_edges: list[tuple[str, str]] = []

@app.get("/graph")
def graph():
    return {"nodes": dict(BASE.nodes(data=True)),
            "edges": [{"u": u, "v": v, **d} for u, v, d in BASE.edges(data=True)]}

@app.post("/route")
def route(req: RouteRequest):
    if req.objective not in OBJECTIVES:
        raise HTTPException(422, "unknown objective")
    G = BASE.copy()  # per-request changes never leak
    for u, v in req.traffic_edges:
        if G.has_edge(u, v):
            G[u][v]["traffic"] = 3.0
    G.remove_edges_from(req.closed_edges)
    try:
        return find_route(G, req.src, req.dst, req.objective, req.turn_penalty,
                          alpha=req.alpha, beta=req.beta, gamma=req.gamma)
    except (nx.NodeNotFound, nx.NetworkXNoPath) as err:
        raise HTTPException(404, str(err))

@app.get("/alternatives")
def get_alternatives(src: str, dst: str, k: int = Query(8, ge=1, le=50)):
    if src not in BASE or dst not in BASE:
        raise HTTPException(404, "unknown node")
    return alternatives(BASE, src, dst, k)
