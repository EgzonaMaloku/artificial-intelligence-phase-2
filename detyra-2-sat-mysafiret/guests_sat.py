"""Ulja e 100 mysafireve ne 10 tavolina me nga 10 karriga, si problem SAT.

    python guests_sat.py                      zgjidh guests.json
    python guests_sat.py --dimacs guests.cnf  shkruan edhe formulen ne formatin DIMACS
    python guests_sat.py --generate --seed 3  gjeneron nje guests.json te ri
"""

from __future__ import annotations

import argparse
import itertools
import json
import random
import time
from pathlib import Path
from typing import Dict, List, Tuple

from pysat.solvers import Cadical153

HERE = Path(__file__).resolve().parent
GUESTS = 100
TABLES = 10
SEATS = 10
MAX_GENDER_DIFF = 3


class Cnf:
    def __init__(self, reserved_vars: int) -> None:
        self.num_vars = reserved_vars
        self.clauses: List[List[int]] = []
        self.counts: Dict[str, int] = {}

    def new_var(self) -> int:
        self.num_vars += 1
        return self.num_vars

    def add(self, group: str, clause: List[int]) -> None:
        self.clauses.append(clause)
        self.counts[group] = self.counts.get(group, 0) + 1

    def at_most_one(self, group: str, lits: List[int]) -> None:
        for a, b in itertools.combinations(lits, 2):
            self.add(group, [-a, -b])

    def at_most_k(self, group: str, lits: List[int], k: int) -> None:
        """Sequential counter (Sinz 2005): s[i][j] is true when at least j+1 of lits[0..i] are true."""
        n = len(lits)
        if k >= n:
            return
        if k == 0:
            for lit in lits:
                self.add(group, [-lit])
            return
        s = [[self.new_var() for _ in range(k)] for _ in range(n - 1)]
        self.add(group, [-lits[0], s[0][0]])
        for j in range(1, k):
            self.add(group, [-s[0][j]])
        for i in range(1, n - 1):
            self.add(group, [-lits[i], s[i][0]])
            self.add(group, [-s[i - 1][0], s[i][0]])
            for j in range(1, k):
                self.add(group, [-lits[i], -s[i - 1][j - 1], s[i][j]])
                self.add(group, [-s[i - 1][j], s[i][j]])
            self.add(group, [-lits[i], -s[i - 1][k - 1]])
        self.add(group, [-lits[n - 1], -s[n - 2][k - 1]])

    def to_dimacs(self) -> str:
        lines = [f"p cnf {self.num_vars} {len(self.clauses)}"]
        lines += [" ".join(map(str, clause)) + " 0" for clause in self.clauses]
        return "\n".join(lines) + "\n"


def x(guest: int, table: int) -> int:
    """Variable x(g,t): guest g sits at table t."""
    return guest * TABLES + table + 1


def max_per_gender() -> int:
    """Largest m with m - (SEATS - m) <= MAX_GENDER_DIFF."""
    return (SEATS + MAX_GENDER_DIFF) // 2


def build_formula(instance: dict) -> Cnf:
    names = [guest["name"] for guest in instance["guests"]]
    index = {name: i for i, name in enumerate(names)}
    men = [i for i, guest in enumerate(instance["guests"]) if guest["gender"] == "male"]
    women = [i for i, guest in enumerate(instance["guests"]) if guest["gender"] == "female"]
    limit = max_per_gender()

    cnf = Cnf(reserved_vars=GUESTS * TABLES)
    for g in range(GUESTS):
        cnf.add("1 secili ne te pakten nje tavoline", [x(g, t) for t in range(TABLES)])
        cnf.at_most_one("2 secili ne te shumten nje tavoline", [x(g, t) for t in range(TABLES)])
    for t in range(TABLES):
        cnf.at_most_k("3 kapaciteti i tavolines", [x(g, t) for g in range(GUESTS)], SEATS)
        cnf.at_most_k("4 gjinia: meshkuj", [x(g, t) for g in men], limit)
        cnf.at_most_k("4 gjinia: femra", [x(g, t) for g in women], limit)
    for a, b in instance["conflicts"]:
        for t in range(TABLES):
            cnf.add("5 nuk mund te ulen bashke", [-x(index[a], t), -x(index[b], t)])
    for a, b in instance["together"]:
        for t in range(TABLES):
            cnf.add("6 duhet te ulen bashke", [-x(index[a], t), x(index[b], t)])
            cnf.add("6 duhet te ulen bashke", [x(index[a], t), -x(index[b], t)])
    cnf.add("7 thyerja e simetrise", [x(0, 0)])
    return cnf


def decode(model: List[int]) -> List[int]:
    true_vars = {lit for lit in model if lit > 0}
    return [next(t for t in range(TABLES) if x(g, t) in true_vars) for g in range(GUESTS)]


def violations(instance: dict, seating: List[int]) -> List[str]:
    index = {guest["name"]: i for i, guest in enumerate(instance["guests"])}
    problems = []
    for t in range(TABLES):
        at_table = [g for g in range(GUESTS) if seating[g] == t]
        men = sum(1 for g in at_table if instance["guests"][g]["gender"] == "male")
        if len(at_table) != SEATS:
            problems.append(f"tavolina {t + 1} ka {len(at_table)} mysafire")
        if abs(men - (len(at_table) - men)) > MAX_GENDER_DIFF:
            problems.append(f"tavolina {t + 1}: {men} meshkuj, {len(at_table) - men} femra")
    for a, b in instance["conflicts"]:
        if seating[index[a]] == seating[index[b]]:
            problems.append(f"{a} dhe {b} jane ne te njejten tavoline")
    for a, b in instance["together"]:
        if seating[index[a]] != seating[index[b]]:
            problems.append(f"{a} dhe {b} jane ne tavolina te ndryshme")
    return problems


def generate(seed: int, conflicts: int, together: int) -> dict:
    """Random instance built around a hidden valid seating, so it is always satisfiable."""
    rng = random.Random(seed)
    limit = max_per_gender()
    genders, hidden = [], []
    for t in range(TABLES):
        men = rng.randint(SEATS - limit, limit)
        genders += ["male"] * men + ["female"] * (SEATS - men)
        hidden += [t] * SEATS
    order = list(range(GUESTS))
    rng.shuffle(order)
    guests = [{"name": f"M{i + 1}", "gender": genders[order[i]]} for i in range(GUESTS)]
    table_of = [hidden[order[i]] for i in range(GUESTS)]

    def pairs(count: int, same_table: bool) -> List[List[str]]:
        chosen = set()
        while len(chosen) < count:
            a, b = sorted(rng.sample(range(GUESTS), 2))
            if (table_of[a] == table_of[b]) == same_table:
                chosen.add((a, b))
        return [[f"M{a + 1}", f"M{b + 1}"] for a, b in sorted(chosen)]

    return {"guests": guests, "conflicts": pairs(conflicts, False), "together": pairs(together, True)}


def print_seating(instance: dict, seating: List[int]) -> None:
    for t in range(TABLES):
        at_table = [g for g in range(GUESTS) if seating[g] == t]
        men = sum(1 for g in at_table if instance["guests"][g]["gender"] == "male")
        names = " ".join(instance["guests"][g]["name"] for g in at_table)
        print(f"Tavolina {t + 1:>2} ({men}M/{len(at_table) - men}F): {names}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--instance", default=str(HERE / "guests.json"))
    parser.add_argument("--generate", action="store_true", help="gjenero instancen para zgjidhjes")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--conflicts", type=int, default=150)
    parser.add_argument("--together", type=int, default=40)
    parser.add_argument("--dimacs", help="ruaj formulen CNF ne kete file")
    args = parser.parse_args()

    path = Path(args.instance)
    if args.generate:
        path.write_text(json.dumps(generate(args.seed, args.conflicts, args.together), indent=1), encoding="utf-8")
        print(f"U gjenerua {path.name}")
    instance = json.loads(path.read_text(encoding="utf-8"))
    men = sum(1 for guest in instance["guests"] if guest["gender"] == "male")
    print(f"{len(instance['guests'])} mysafire ({men} meshkuj), {len(instance['conflicts'])} cifte qe nuk ulen bashke, "
          f"{len(instance['together'])} cifte qe ulen bashke")

    cnf = build_formula(instance)
    print(f"\nFormula: {cnf.num_vars} variabla ({GUESTS * TABLES} x(g,t) + {cnf.num_vars - GUESTS * TABLES} ndihmese), "
          f"{len(cnf.clauses)} klauzola")
    for group, count in sorted(cnf.counts.items()):
        print(f"  {group:<40}{count:>8}")
    if args.dimacs:
        Path(args.dimacs).write_text(cnf.to_dimacs(), encoding="utf-8")
        print(f"Formula u ruajt ne {args.dimacs}")

    started = time.perf_counter()
    with Cadical153(bootstrap_with=cnf.clauses) as solver:
        satisfiable = solver.solve()
        model = solver.get_model() if satisfiable else None
    print(f"\nZgjidhesi CaDiCaL: {'SAT' if satisfiable else 'UNSAT'} ne {time.perf_counter() - started:.2f} s\n")
    if not satisfiable:
        print("Nuk ekziston ulje qe plotson te gjitha kushtet.")
        return

    seating = decode(model)
    print_seating(instance, seating)
    problems = violations(instance, seating)
    print("\nKontrolli i pavarur: " + ("te gjitha kushtet plotesohen" if not problems else "; ".join(problems)))


if __name__ == "__main__":
    main()
