"""Killer Sudoku si problem CSP: backtracking me MRV dhe propagim te kufizimeve.

    python killer_sudoku.py                       zgjidh puzzle.json
    python killer_sudoku.py --compare             krahason nivelet e propagimit
    python killer_sudoku.py --generate --seed 5   gjeneron nje puzzle.json te ri me zgjidhje unike
"""

from __future__ import annotations

import argparse
import itertools
import json
import random
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
ALL = 0b1111111110  # bits 1..9
DIGITS = range(1, 10)

ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
COLS = [[r * 9 + c for r in range(9)] for c in range(9)]
BOXES = [[(br + r) * 9 + bc + c for r in range(3) for c in range(3)] for br in (0, 3, 6) for bc in (0, 3, 6)]
UNITS = ROWS + COLS + BOXES


def bit(digit: int) -> int:
    return 1 << digit


def digits_of(mask: int) -> List[int]:
    return [d for d in DIGITS if mask & bit(d)]


def single_digit(mask: int) -> int:
    return mask.bit_length() - 1


def cell_name(index: int) -> str:
    return f"r{index // 9 + 1}c{index % 9 + 1}"


def parse_cell(name: str) -> int:
    row, col = name.lower().lstrip("r").split("c")
    return (int(row) - 1) * 9 + int(col) - 1


@dataclass
class Cage:
    total: int
    cells: List[int]
    combos: List[int]
    """Every set of len(cells) distinct digits that sums to total, as a bitmask."""


def make_cage(total: int, cells: List[int]) -> Cage:
    combos = [sum(bit(d) for d in combo) for combo in itertools.combinations(DIGITS, len(cells)) if sum(combo) == total]
    return Cage(total, cells, combos)


class KillerSudoku:
    def __init__(self, cages: List[Tuple[int, List[int]]]) -> None:
        self.cages = [make_cage(total, cells) for total, cells in cages]
        owner = [-1] * 81
        for index, cage in enumerate(self.cages):
            for cell in cage.cells:
                if owner[cell] != -1:
                    raise ValueError(f"{cell_name(cell)} eshte ne dy kafaze")
                owner[cell] = index
        missing = [cell_name(i) for i in range(81) if owner[i] == -1]
        if missing:
            raise ValueError(f"Qeliza pa kafaz: {', '.join(missing)}")
        if sum(cage.total for cage in self.cages) != 405:
            raise ValueError("Shuma e kafazeve duhet te jete 405 (9 x 45)")
        self.cage_of = [self.cages[owner[i]] for i in range(81)]
        self.peers = []
        for i in range(81):
            peers = {j for unit in UNITS if i in unit for j in unit} | set(self.cage_of[i].cells)
            peers.discard(i)
            self.peers.append(sorted(peers))

    @classmethod
    def from_json(cls, data: dict) -> "KillerSudoku":
        return cls([(cage["sum"], [parse_cell(name) for name in cage["cells"]]) for cage in data["cages"]])

    def to_json(self) -> dict:
        return {"cages": [{"sum": cage.total, "cells": [cell_name(i) for i in cage.cells]} for cage in self.cages]}


@dataclass
class Stats:
    nodes: int = 0
    backtracks: int = 0
    limit_reached: bool = False


class Solver:
    """level 'fc': forward checking (remove an assigned digit from its peers) and a sum bound check.
    level 'full': also hidden singles and cage-combination consistency, run to a fixpoint."""

    def __init__(self, puzzle: KillerSudoku, level: str = "full", max_nodes: Optional[int] = None) -> None:
        self.puzzle = puzzle
        self.level = level
        self.max_nodes = max_nodes
        self.stats = Stats()

    def propagate(self, domains: List[int]) -> bool:
        changed = True
        while changed:
            changed = False
            for i in range(81):
                mask = domains[i]
                if mask == 0:
                    return False
                if mask & (mask - 1) == 0:
                    for j in self.puzzle.peers[i]:
                        if domains[j] & mask:
                            domains[j] &= ~mask
                            if domains[j] == 0:
                                return False
                            changed = True
            if self.level == "fc":
                return self.sum_bounds_hold(domains)
            for cage in self.puzzle.cages:
                result = self.restrict_cage(cage, domains)
                if result is None:
                    return False
                changed |= result
            for unit in UNITS:
                result = self.hidden_singles(unit, domains)
                if result is None:
                    return False
                changed |= result
        return True

    def sum_bounds_hold(self, domains: List[int]) -> bool:
        for cage in self.puzzle.cages:
            low = sum((domains[i] & -domains[i]).bit_length() - 1 for i in cage.cells)
            high = sum(domains[i].bit_length() - 1 for i in cage.cells)
            if not low <= cage.total <= high:
                return False
        return True

    @staticmethod
    def restrict_cage(cage: Cage, domains: List[int]) -> Optional[bool]:
        cell_domains = [domains[i] for i in cage.cells]
        union = 0
        for mask in cell_domains:
            union |= mask
        allowed = 0
        for combo in cage.combos:
            if combo & ~union == 0 and all(mask & combo for mask in cell_domains):
                allowed |= combo
        if allowed == 0:
            return None
        changed = False
        for i in cage.cells:
            if domains[i] & ~allowed:
                domains[i] &= allowed
                changed = True
        return changed

    @staticmethod
    def hidden_singles(unit: List[int], domains: List[int]) -> Optional[bool]:
        changed = False
        for d in DIGITS:
            places = [i for i in unit if domains[i] & bit(d)]
            if not places:
                return None
            if len(places) == 1 and domains[places[0]] != bit(d):
                domains[places[0]] = bit(d)
                changed = True
        return changed

    def solve(self, limit: int = 1) -> List[List[int]]:
        solutions: List[List[int]] = []
        self.search([ALL] * 81, solutions, limit)
        return solutions

    def search(self, domains: List[int], solutions: List[List[int]], limit: int) -> None:
        if self.max_nodes is not None and self.stats.nodes >= self.max_nodes:
            self.stats.limit_reached = True
            return
        self.stats.nodes += 1
        if not self.propagate(domains):
            self.stats.backtracks += 1
            return
        open_cells = [i for i in range(81) if domains[i] & (domains[i] - 1)]
        if not open_cells:
            grid = [single_digit(mask) for mask in domains]
            if self.is_valid(grid):
                solutions.append(grid)
            else:
                self.stats.backtracks += 1
            return
        cell = min(open_cells, key=lambda i: bin(domains[i]).count("1"))
        for d in digits_of(domains[cell]):
            child = domains[:]
            child[cell] = bit(d)
            self.search(child, solutions, limit)
            if len(solutions) >= limit or self.stats.limit_reached:
                return

    def is_valid(self, grid: List[int]) -> bool:
        if any(sorted(grid[i] for i in unit) != list(DIGITS) for unit in UNITS):
            return False
        for cage in self.puzzle.cages:
            values = [grid[i] for i in cage.cells]
            if len(set(values)) != len(values) or sum(values) != cage.total:
                return False
        return True


def render(grid: List[int]) -> str:
    lines = []
    for r in range(9):
        if r in (3, 6):
            lines.append("------+-------+------")
        row = [str(grid[r * 9 + c]) for c in range(9)]
        lines.append(" ".join(row[0:3]) + " | " + " ".join(row[3:6]) + " | " + " ".join(row[6:9]))
    return "\n".join(lines)


def render_cages(puzzle: KillerSudoku) -> str:
    """Each cage gets a letter label; the cage sum is listed below the grid."""
    labels: Dict[int, str] = {}
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    names = list(letters) + [a + b for a in letters for b in letters]
    for index, cage in enumerate(puzzle.cages):
        for cell in cage.cells:
            labels[cell] = names[index]
    lines = []
    for r in range(9):
        cells = [labels[r * 9 + c] for c in range(9)]
        lines.append(" ".join(cells[0:3]) + " | " + " ".join(cells[3:6]) + " | " + " ".join(cells[6:9]))
        if r in (2, 5):
            lines.append("------+-------+------")
    sums = ", ".join(f"{names[i]}={cage.total}" for i, cage in enumerate(puzzle.cages))
    return "\n".join(lines) + "\n\nShumat: " + sums


def random_solution(rng: random.Random) -> List[int]:
    def shuffled_groups() -> List[int]:
        groups = rng.sample(range(3), 3)
        return [g * 3 + i for g in groups for i in rng.sample(range(3), 3)]

    rows, cols = shuffled_groups(), shuffled_groups()
    digits = rng.sample(list(DIGITS), 9)
    return [digits[(rows[r] * 3 + rows[r] // 3 + cols[c]) % 9] for r in range(9) for c in range(9)]


def random_cages(grid: List[int], rng: random.Random, max_size: int) -> List[Tuple[int, List[int]]]:
    free = set(range(81))
    cages = []
    while free:
        start = rng.choice(sorted(free))
        cells, used = [start], {grid[start]}
        free.discard(start)
        target = rng.choice([size for size in (2, 2, 3, 3, 3, 4, 4, 5) if size <= max_size])
        while len(cells) < target:
            neighbors = [
                n for i in cells for n in (i - 9, i + 9, i - 1 if i % 9 else -1, i + 1 if i % 9 < 8 else -1)
                if n in free and grid[n] not in used
            ]
            if not neighbors:
                break
            pick = rng.choice(neighbors)
            cells.append(pick)
            used.add(grid[pick])
            free.discard(pick)
        cages.append((sum(grid[i] for i in cells), sorted(cells)))
    return cages


def generate(seed: int, max_size: int = 5, attempts: int = 200) -> KillerSudoku:
    rng = random.Random(seed)
    for _ in range(attempts):
        grid = random_solution(rng)
        puzzle = KillerSudoku(random_cages(grid, rng, max_size))
        if len(Solver(puzzle).solve(limit=2)) == 1:
            return puzzle
    raise RuntimeError("Nuk u gjet puzzle me zgjidhje unike; provo nje seed tjeter")


def run(puzzle: KillerSudoku, level: str, max_nodes: int) -> Tuple[Solver, List[List[int]], float]:
    solver = Solver(puzzle, level, max_nodes)
    started = time.perf_counter()
    solutions = solver.solve(limit=2)
    return solver, solutions, time.perf_counter() - started


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--puzzle", default=str(HERE / "puzzle.json"))
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--compare", action="store_true", help="krahaso 'fc' me 'full'")
    parser.add_argument("--max-nodes", type=int, default=200_000)
    args = parser.parse_args()

    path = Path(args.puzzle)
    if args.generate:
        path.write_text(json.dumps(generate(args.seed).to_json(), indent=1), encoding="utf-8")
        print(f"U gjenerua {path.name}")
    puzzle = KillerSudoku.from_json(json.loads(path.read_text(encoding="utf-8")))
    print(f"{len(puzzle.cages)} kafaze:\n")
    print(render_cages(puzzle))

    levels = ["fc", "full"] if args.compare else ["full"]
    for level in levels:
        solver, solutions, seconds = run(puzzle, level, args.max_nodes)
        if solver.stats.limit_reached:
            outcome = f"u ndal te kufiri prej {args.max_nodes} nyjesh"
        else:
            outcome = "zgjidhja " + ("unike" if len(solutions) == 1 else ("jo unike" if solutions else "nuk ekziston"))
        print(f"\nPropagimi '{level}': {solver.stats.nodes} nyje, {solver.stats.backtracks} kthime mbrapa, "
              f"{seconds * 1000:.1f} ms, {outcome}")
        if solutions:
            best = solutions[0]
    if solutions:
        print("\n" + render(best))


if __name__ == "__main__":
    main()
