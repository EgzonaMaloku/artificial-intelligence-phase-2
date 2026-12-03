"""SpOC 3: Torso Decompositions me metaheuristika (min-degree i rastesishem + Simulated Annealing).

    python torso.py --check-example           kontrollon vleresimin me shembullin e ESA-s
    python torso.py easy --time 60            optimizon grafin easy per 60 sekonda
    python torso.py easy medium hard --time 120

Per cdo graf shkruhet submission_<graf>.json ne formatin e ESA-s, me deri 20 vektore.
"""

from __future__ import annotations

import argparse
import heapq
import json
import math
import random
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
PROBLEM_IDS = {"easy": "small-graph", "medium": "medium-graph", "hard": "large-graph"}
MAX_WIDTH = 501
MAX_VECTORS = 20


class Graph:
    def __init__(self, n: int, edges: List[Tuple[int, int]]) -> None:
        self.n = n
        self.edges = edges
        self.masks = [0] * n
        for u, v in edges:
            self.masks[u] |= 1 << v
            self.masks[v] |= 1 << u

    @classmethod
    def load(cls, path: Path) -> "Graph":
        edges = set()
        for line in path.read_text(encoding="utf-8").split("\n"):
            parts = line.split()
            if len(parts) >= 2:
                u, v = int(parts[0]), int(parts[1])
                if u != v:
                    edges.add((min(u, v), max(u, v)))
        n = 1 + max(max(edge) for edge in edges)
        return cls(n, sorted(edges))


def out_degrees(graph: Graph, perm: List[int]) -> List[int]:
    """Out-degree of the vertex at every position, after the fill-in edges of the elimination.

    Scanning left to right, the out-neighbors of u form a clique. Instead of adding all
    those edges at once, the out-neighbors (minus the first one, m) are merged into m's
    out-neighborhood. When m is reached they move on to the next first neighbor, so every
    vertex of the clique receives the later ones exactly when it is scanned. This gives
    the same out-degrees as the full procedure in O(n + m) big-integer operations.
    """
    n = graph.n
    pos = [0] * n
    for i, v in enumerate(perm):
        pos[v] = i
    out = [0] * n
    for u, v in graph.edges:
        a, b = pos[u], pos[v]
        if a < b:
            out[a] |= 1 << b
        else:
            out[b] |= 1 << a
    degrees = [0] * n
    for i in range(n):
        s = out[i]
        if s:
            degrees[i] = s.bit_count()
            low = s & -s
            rest = s ^ low
            if rest:
                out[low.bit_length() - 1] |= rest
    return degrees


def torso_width(degrees: List[int], t: int) -> int:
    return max(degrees[t:])


def staircase(degrees: List[int]) -> List[Tuple[int, int]]:
    """Every non-dominated (t, width) pair one permutation offers: the smallest t for each width."""
    suffix = [0] * len(degrees)
    running = 0
    for t in range(len(degrees) - 1, -1, -1):
        running = max(running, degrees[t])
        suffix[t] = running
    result = []
    for t in range(len(degrees)):
        if t == 0 or suffix[t] < suffix[t - 1]:
            result.append((t, suffix[t]))
    return result


@dataclass
class Archive:
    """Pareto archive keyed by width: the smallest threshold t found for each width."""
    n: int
    best: Dict[int, Tuple[int, List[int]]] = field(default_factory=dict)

    def update(self, perm: List[int], degrees: List[int]) -> bool:
        improved = False
        for t, width in staircase(degrees):
            current = self.best.get(width)
            if current is None or t < current[0]:
                self.best[width] = (t, perm[:])
                improved = True
        return improved

    def front(self) -> List[Tuple[int, int, List[int]]]:
        """Non-dominated points (t, width, perm), sorted by t."""
        points = []
        best_t = math.inf
        for width in sorted(self.best):
            t, perm = self.best[width]
            if t < best_t:
                points.append((t, width, perm))
                best_t = t
        return sorted(points)


def hypervolume(points: List[Tuple[int, int]], n: int) -> float:
    """2-D hypervolume for minimizing (t, width), reference point (n, 501), normalized to [0, 1]."""
    total = 0.0
    previous_width = MAX_WIDTH
    for t, width in sorted(points):
        width = min(width, MAX_WIDTH)
        if width < previous_width:
            total += (n - t) * (previous_width - width)
            previous_width = width
    return total / (n * MAX_WIDTH)


def select(front: List[Tuple[int, int, List[int]]], n: int, k: int) -> List[Tuple[int, int, List[int]]]:
    """Greedy: repeatedly add the point that raises the hypervolume the most."""
    chosen: List[Tuple[int, int, List[int]]] = []
    remaining = list(front)
    while remaining and len(chosen) < k:
        base = hypervolume([(t, w) for t, w, _ in chosen], n)
        gains = [hypervolume([(t, w) for t, w, _ in chosen] + [(p[0], p[1])], n) - base for p in remaining]
        best = max(range(len(remaining)), key=gains.__getitem__)
        if gains[best] <= 0:
            break
        chosen.append(remaining.pop(best))
    return sorted(chosen)


def min_degree_order(graph: Graph, rng: random.Random) -> List[int]:
    """Greedy elimination: always eliminate a vertex of smallest current degree, ties at random."""
    adj = graph.masks[:]
    eliminated = [False] * graph.n
    heap = [(adj[v].bit_count(), rng.random(), v) for v in range(graph.n)]
    heapq.heapify(heap)
    order = []
    while heap:
        degree, _, v = heapq.heappop(heap)
        if eliminated[v] or degree != adj[v].bit_count():
            continue
        eliminated[v] = True
        order.append(v)
        neighbors = adj[v]
        rest = neighbors
        clear_v = ~(1 << v)
        while rest:
            low = rest & -rest
            rest ^= low
            w = low.bit_length() - 1
            adj[w] = (adj[w] | neighbors) & ~low & clear_v
            heapq.heappush(heap, (adj[w].bit_count(), rng.random(), w))
        adj[v] = 0
    return order


def anneal(graph: Graph, archive: Archive, perm: List[int], t: int, width_cap: int, mode: str,
           rng: random.Random, deadline: float, iterations: int) -> None:
    """Simulated Annealing on the permutation, in one of two scalarizations of the two objectives.

    mode "width": t is fixed, minimize the torso width. Energy = width + (number of torso
        vertices that reach it) / n, so removing one bottleneck vertex already counts.
    mode "size": the width cap W is fixed, minimize t, i.e. grow the torso. t_W is one past
        the last position whose out-degree exceeds W. Energy = t_W / 10 + (number of
        positions above W) / n.
    """
    n = graph.n
    current = perm[:]
    degrees = out_degrees(graph, current)

    def threshold(degs: List[int]) -> int:
        for p in range(n - 1, -1, -1):
            if degs[p] > width_cap:
                return p + 1
        return 0

    def energy(degs: List[int]) -> float:
        if mode == "width":
            width = max(degs[t:])
            return width + sum(1 for d in degs[t:] if d == width) / n
        return threshold(degs) / 10 + sum(1 for d in degs if d > width_cap) / n

    def bottlenecks(degs: List[int]) -> List[int]:
        if mode == "width":
            width = max(degs[t:])
            return [p for p in range(t, n) if degs[p] == width]
        return [p for p in range(n) if degs[p] > width_cap] or [rng.randrange(n)]

    current_energy = energy(degrees)
    temperature, final_temperature = 1.0, 0.02
    cooling = (final_temperature / temperature) ** (1 / max(1, iterations))
    for _ in range(iterations):
        if time.perf_counter() > deadline:
            return
        candidate = current[:]
        if rng.random() < 0.7:
            source = rng.choice(bottlenecks(degrees))
            vertex = candidate.pop(source)
            candidate.insert(rng.randrange(n), vertex)
        else:
            a, b = rng.randrange(n), rng.randrange(n)
            candidate[a], candidate[b] = candidate[b], candidate[a]
        candidate_degrees = out_degrees(graph, candidate)
        archive.update(candidate, candidate_degrees)
        candidate_energy = energy(candidate_degrees)
        delta = candidate_energy - current_energy
        if delta <= 0 or rng.random() < math.exp(-delta / temperature):
            current, degrees, current_energy = candidate, candidate_degrees, candidate_energy
        temperature *= cooling


@dataclass
class RunLog:
    greedy_runs: int = 0
    anneal_runs: int = 0
    hv_after_greedy: float = 0.0


def optimize(graph: Graph, seconds: float, seed: int, greedy_share: float = 0.25) -> Tuple[Archive, RunLog]:
    rng = random.Random(seed)
    archive = Archive(graph.n)
    log = RunLog()
    started = time.perf_counter()
    greedy_deadline = started + seconds * greedy_share
    deadline = started + seconds

    while log.greedy_runs == 0 or time.perf_counter() < greedy_deadline:
        order = min_degree_order(graph, rng)
        archive.update(order, out_degrees(graph, order))
        log.greedy_runs += 1
    greedy_choice = select(archive.front(), graph.n, MAX_VECTORS)
    log.hv_after_greedy = hypervolume([(t, w) for t, w, _ in greedy_choice], graph.n)

    sample = time.perf_counter()
    out_degrees(graph, archive.front()[0][2])
    eval_seconds = max(1e-4, time.perf_counter() - sample)
    iterations = max(20, min(400, int(seconds * 0.05 / eval_seconds)))

    while time.perf_counter() < deadline:
        front = select(archive.front(), graph.n, MAX_VECTORS)
        t, width, perm = rng.choice(front)
        mode = rng.choice(["width", "size"])
        anneal(graph, archive, perm, t, width, mode, rng, deadline, iterations)
        log.anneal_runs += 1
    return archive, log


def check_example() -> None:
    edges = [(0, 1), (0, 2), (1, 6), (2, 8), (3, 8), (3, 9), (4, 5), (4, 6), (4, 7)]
    graph = Graph(10, edges)
    x = [0, 1, 2, 4, 5, 3, 6, 8, 9, 7, 6]
    degrees = out_degrees(graph, x[:-1])
    t = x[-1]
    print(f"Shembulli i ESA-s: madhesia e torsos {graph.n - t}, gjeresia {torso_width(degrees, t)} "
          f"(pritet 4 dhe 2)")


def write_submission(name: str, chosen: List[Tuple[int, int, List[int]]]) -> Path:
    vectors = [perm + [t] for t, _, perm in chosen]
    payload = [{
        "decisionVector": vectors,
        "problem": PROBLEM_IDS[name],
        "challenge": "spoc-3-torso-decompositions",
    }]
    path = HERE / f"submission_{name}.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def verify(graph: Graph, chosen: List[Tuple[int, int, List[int]]]) -> None:
    for t, width, perm in chosen:
        assert sorted(perm) == list(range(graph.n)), "nuk eshte permutacion"
        assert 0 <= t < graph.n
        assert torso_width(out_degrees(graph, perm), t) == width, "gjeresia nuk perputhet"


def run_graph(name: str, seconds: float, seed: int) -> None:
    graph = Graph.load(HERE / "data" / f"{name}.gr")
    print(f"\n=== {name}: {graph.n} kulme, {len(graph.edges)} brinje, {seconds:.0f} s")
    archive, log = optimize(graph, seconds, seed)
    chosen = select(archive.front(), graph.n, MAX_VECTORS)
    verify(graph, chosen)
    hv = hypervolume([(t, w) for t, w, _ in chosen], graph.n)
    print(f"min-degree: {log.greedy_runs} ndertime, HV {log.hv_after_greedy:.4f}")
    print(f"pas SA ({log.anneal_runs} ekzekutime): HV {hv:.4f}, {len(archive.front())} pika ne front")
    print("madhesia e torsos (n - t) : gjeresia")
    print("  " + ", ".join(f"{graph.n - t}:{w}" for t, w, _ in chosen))
    print(f"U shkrua {write_submission(name, chosen).name}")


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("graphs", nargs="*", help="easy, medium, hard")
    parser.add_argument("--time", type=float, default=60, help="sekonda per graf")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--check-example", action="store_true")
    args = parser.parse_args(argv)
    unknown = [name for name in args.graphs if name not in PROBLEM_IDS]
    if unknown:
        parser.error(f"graf i panjohur: {', '.join(unknown)}; zgjidh nga easy, medium, hard")
    if args.check_example or not args.graphs:
        check_example()
    for name in args.graphs:
        run_graph(name, args.time, args.seed)


if __name__ == "__main__":
    main()
