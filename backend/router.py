"""Turn-aware Dijkstra / A* with several objectives, plus Pareto alternatives."""
import heapq
from itertools import islice
from math import asin, atan2, cos, degrees, radians, sin, sqrt
import networkx as nx

OBJECTIVES = ("time", "distance", "money", "eco", "weighted")

def haversine_m(a, b):
    la1, lo1, la2, lo2 = map(radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    h = sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371000 * asin(sqrt(h))

def bearing(a, b):
    return degrees(atan2(b["lon"] - a["lon"], b["lat"] - a["lat"]))

def edge_time(G, prev, u, v, turn_penalty):
    e = G[u][v]
    t = e["distance_m"] / (e["speed_kph"] / 3.6) * e["traffic"]
    if prev is not None:
        change = abs(bearing(G.nodes[u], G.nodes[v]) - bearing(G.nodes[prev], G.nodes[u])) % 360
        if min(change, 360 - change) > 10:  # only real turns are penalised
            t += turn_penalty
    return t

def directions(G, path):
    steps, last = [], None
    for u, v in zip(path, path[1:]):
        heading = bearing(G.nodes[u], G.nodes[v])
        change = 0 if last is None else (heading - last + 180) % 360 - 180
        metres, last = G[u][v]["distance_m"], heading
        compass = ("north", "northeast", "east", "southeast", "south",
                   "southwest", "west", "northwest")[round(heading / 45) % 8]
        if steps and abs(change) <= 10:
            steps[-1][1] += metres
        else:
            move = "Head" if not steps else "Turn right," if change > 0 else "Turn left,"
            steps.append([f"{move} {compass}", metres])
    return [f"{text} for {metres} m" for text, metres in steps] + ["Arrive"]

def path_stats(G, path, turn_penalty=10):
    time = dist = tolls = 0
    for i, (u, v) in enumerate(zip(path, path[1:])):
        time += edge_time(G, path[i - 1] if i else None, u, v, turn_penalty)
        dist += G[u][v]["distance_m"]
        tolls += G[u][v]["toll"]
    return {"path": path, "eta_sec": round(time, 1), "distance_m": dist, "toll_segments": tolls, "directions": directions(G, path)}

def find_route(G, src, dst, objective="time", turn_penalty=10, use_astar=True,
               alpha=1.0, beta=0.2, gamma=5.0):
    if objective not in OBJECTIVES:
        raise ValueError(f"unknown objective: {objective}")
    if src not in G or dst not in G:
        raise nx.NodeNotFound("unknown node")
    top_mps = max(d["speed_kph"] for *_, d in G.edges(data=True)) / 3.6

    def cost(prev, u, v):
        e, t = G[u][v], edge_time(G, prev, u, v, turn_penalty)
        return {"time": t,
                "distance": e["distance_m"],
                "money": e["toll"] * 1e6 + t,  # fewest tolls, then fastest
                "eco": t * (0.9 if e["toll"] else 1.0),
                "weighted": alpha * t + beta * e["distance_m"] / 1000 + gamma * e["toll"]}[objective]

    def heuristic(n):  # never overestimates the remaining cost
        if not use_astar:
            return 0
        d = haversine_m(G.nodes[n], G.nodes[dst])
        t = d / top_mps
        return {"time": t, "distance": d, "money": t, "eco": 0.9 * t,
                "weighted": alpha * t + beta * d / 1000}[objective]

    queue = [(heuristic(src), 0, [src])]
    seen = set()
    while queue:
        _, so_far, path = heapq.heappop(queue)
        node, prev = path[-1], path[-2] if len(path) > 1 else None
        if (node, prev) in seen:
            continue
        seen.add((node, prev))
        if node == dst:
            return {**path_stats(G, path, turn_penalty), "states_explored": len(seen)}
        for nxt in G.successors(node):
            c = so_far + cost(prev, node, nxt)
            heapq.heappush(queue, (c + heuristic(nxt), c, path + [nxt]))
    raise nx.NetworkXNoPath("no route")

def alternatives(G, src, dst, k=8):
    """Pareto-optimal (time, distance, tolls) routes among the k shortest by distance-over-speed."""
    weight = lambda u, v, e: e["distance_m"] / e["speed_kph"] * e["traffic"]
    routes = [path_stats(G, p) for p in islice(nx.shortest_simple_paths(G, src, dst, weight=weight), k)]
    key = lambda r: (r["eta_sec"], r["distance_m"], r["toll_segments"])
    dominates = lambda a, b: key(a) != key(b) and all(x <= y for x, y in zip(key(a), key(b)))
    return [r for r in routes if not any(dominates(o, r) for o in routes)]
