"""Synthetic 5x5 city grid: build it and load it as a directed graph."""
import networkx as nx

def build_graph(n: int = 5) -> nx.DiGraph:
    G = nx.DiGraph()
    for i in range(n):
        for j in range(n):
            G.add_node(f"N{i}_{j}", lat=12.90 + i * 0.002, lon=77.50 + j * 0.002)

    def road(u, v, dist, speed, toll=0, two_way=True):
        for a, b in [(u, v), (v, u)] if two_way else [(u, v)]:
            G.add_edge(a, b, distance_m=dist, speed_kph=speed, toll=toll, traffic=1.0)

    for i in range(n):
        for j in range(n):
            if j + 1 < n:
                fast = i == 2  # row 2 is a tolled avenue
                road(f"N{i}_{j}", f"N{i}_{j+1}", 300, 70 if fast else 40, int(fast))
            if i + 1 < n:
                road(f"N{i}_{j}", f"N{i+1}_{j}", 300, 35)
    road("N0_0", "N1_1", 420, 50, two_way=False)  # one-way shortcut
    return G
