"""Blocked N-Queens: N queens on the free cells of an NxN board, no two attacking.

The file has three parts: the problem model, the heuristics, and A*.

Rows and columns are 0-indexed inside the code. The ASP input format of the
competition (num(i). block(i,j).) is 1-indexed and is converted on load.
"""

from __future__ import annotations

import heapq
import itertools
import math
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, FrozenSet, Iterable, List, Optional, Tuple

Cell = Tuple[int, int]
State = Tuple[int, ...]
"""state[r] is the column of the queen in row r; rows 0..len(state)-1 are filled."""

INF = math.inf


# Problem

_NUM = re.compile(r"\bnum\(\s*(\d+)\s*\)")
_BLOCK = re.compile(r"\bblock\(\s*(\d+)\s*,\s*(\d+)\s*\)")


@dataclass(frozen=True)
class BlockedQueens:
    n: int
    blocked: FrozenSet[Cell] = frozenset()

    def __post_init__(self) -> None:
        if self.n < 1:
            raise ValueError(f"N duhet te jete >= 1, u dha {self.n}")
        for row, col in self.blocked:
            if not (0 <= row < self.n and 0 <= col < self.n):
                raise ValueError(f"Qeliza e bllokuar ({row + 1},{col + 1}) eshte jashte tabeles {self.n}x{self.n}")

    @classmethod
    def create(cls, n: int, blocked: Iterable[Cell] = ()) -> "BlockedQueens":
        return cls(n, frozenset(blocked))

    @classmethod
    def from_asp(cls, text: str) -> "BlockedQueens":
        nums = [int(m.group(1)) for m in _NUM.finditer(text)]
        if not nums:
            raise ValueError("Instanca nuk ka asnje fakt num(i).")
        blocked = {(int(m.group(1)) - 1, int(m.group(2)) - 1) for m in _BLOCK.finditer(text)}
        return cls.create(max(nums), blocked)

    @classmethod
    def from_file(cls, path: "str | Path") -> "BlockedQueens":
        return cls.from_asp(Path(path).read_text(encoding="utf-8"))

    def is_attacked(self, state: State, row: int, col: int) -> bool:
        for placed_row, placed_col in enumerate(state):
            if placed_col == col or abs(placed_col - col) == abs(placed_row - row):
                return True
        return False

    def is_safe(self, state: State, row: int, col: int) -> bool:
        return (row, col) not in self.blocked and not self.is_attacked(state, row, col)

    def available_columns(self, state: State, row: int) -> List[int]:
        return [col for col in range(self.n) if self.is_safe(state, row, col)]

    def remaining_availability(self, state: State) -> List[List[int]]:
        """Available columns for every row that has no queen yet."""
        return [self.available_columns(state, row) for row in range(len(state), self.n)]

    def is_goal(self, state: State) -> bool:
        return len(state) == self.n

    def is_solution(self, state: State) -> bool:
        if len(state) != self.n:
            return False
        return all(self.is_safe(state[:row], row, col) for row, col in enumerate(state))

    def solution_to_asp(self, state: State) -> str:
        return " ".join(f"queen({row + 1},{col + 1})." for row, col in enumerate(state))

    def render(self, state: State = ()) -> str:
        lines = []
        for row in range(self.n):
            cells = []
            for col in range(self.n):
                if row < len(state) and state[row] == col:
                    cells.append("Q")
                elif (row, col) in self.blocked:
                    cells.append("X")
                else:
                    cells.append(".")
            lines.append(" ".join(cells))
        return "\n".join(lines)


# Heuristics
#
# Every action places one queen in the next empty row and costs 1, so for a state s
# with k queens the true remaining cost is h*(s) = N - k if s can be completed to a
# solution, and inf otherwise. A heuristic is admissible when h(s) <= h*(s) for every s.

Heuristic = Callable[[BlockedQueens, State], float]


def h_remaining(problem: BlockedQueens, state: State) -> float:
    """h1: queens still to place. Admissible, but f = g + h = N for every state."""
    return problem.n - len(state)


def h_critical_rows(problem: BlockedQueens, state: State) -> float:
    """h2: remaining queens plus the rows that have at most one free, unattacked cell left.

    Not admissible: a solvable state can contain a row with exactly one option, and then
    h2(s) > N - k = h*(s).
    """
    rows = problem.remaining_availability(state)
    critical = sum(1 for cols in rows if len(cols) <= 1)
    return len(rows) + critical


def h_lost_cells(problem: BlockedQueens, state: State) -> float:
    """h3: remaining queens plus the lost (blocked or attacked) cells in the empty rows, in whole rows.

    Not admissible: lost cells do not make a solvable state longer to finish, they only
    make it harder to find.
    """
    rows = problem.remaining_availability(state)
    lost = sum(problem.n - len(cols) for cols in rows)
    return len(rows) + math.ceil(lost / problem.n)


def h_admissible(problem: BlockedQueens, state: State) -> float:
    """Proposed admissible heuristic: N - k, or inf when the state provably cannot be completed.

    Dead state 1 (from h2): an empty row has no free, unattacked cell.
    Dead state 2 (from h3): the empty rows together have fewer distinct free columns
    than queens still to place; each queen needs its own column (pigeonhole).
    """
    rows = problem.remaining_availability(state)
    if any(not cols for cols in rows):
        return INF
    free_columns = set()
    for cols in rows:
        free_columns.update(cols)
    if len(free_columns) < len(rows):
        return INF
    return len(rows)


HEURISTICS: Dict[str, Heuristic] = {
    "remaining": h_remaining,
    "critical_rows": h_critical_rows,
    "lost_cells": h_lost_cells,
    "admissible": h_admissible,
}


# A*


@dataclass
class SearchResult:
    solutions: List[State] = field(default_factory=list)
    expanded: int = 0
    generated: int = 0
    pruned: int = 0
    max_frontier: int = 0
    limit_reached: bool = False
    elapsed_seconds: float = 0.0

    @property
    def solution(self) -> Optional[State]:
        return self.solutions[0] if self.solutions else None


def astar(
    problem: BlockedQueens,
    heuristic: Heuristic,
    *,
    tie_breaker: Optional[Heuristic] = None,
    find_all: bool = False,
    max_expansions: Optional[int] = None,
) -> SearchResult:
    """Run A* with f(s) = g(s) + h(s), g(s) = number of queens placed.

    Ties on f go to the deeper state (larger g), then to the lower tie_breaker value,
    then to the state generated first. A state with h = inf cannot reach a goal and is
    never added to the frontier.

    The state space is a tree (each state has exactly one parent), so no closed set is
    needed.
    """
    started = time.perf_counter()
    result = SearchResult()
    sequence = itertools.count()
    frontier: list = []

    def push(state: State) -> None:
        h = heuristic(problem, state)
        if h == INF:
            result.pruned += 1
            return
        g = len(state)
        secondary = tie_breaker(problem, state) if tie_breaker else 0
        heapq.heappush(frontier, (g + h, -g, secondary, next(sequence), state))
        result.generated += 1

    push(())
    while frontier:
        result.max_frontier = max(result.max_frontier, len(frontier))
        *_, state = heapq.heappop(frontier)

        if problem.is_goal(state):
            result.solutions.append(state)
            if not find_all:
                break
            continue

        if max_expansions is not None and result.expanded >= max_expansions:
            result.limit_reached = True
            break

        result.expanded += 1
        row = len(state)
        for col in problem.available_columns(state, row):
            push(state + (col,))

    result.elapsed_seconds = time.perf_counter() - started
    return result
