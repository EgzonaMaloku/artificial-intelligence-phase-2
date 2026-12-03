"""Zgjidh nje instance te Blocked N-Queens me A*, ose krahaso heuristikat.

Shembuj:
    python main.py instances/example.lp
    python main.py instances/example.lp --heuristic all
    python main.py -n 8 --block 1,1 2,2 4,3 --heuristic admissible --all
    python main.py --experiments
"""

from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path
from typing import List, Optional, Tuple

from blocked_queens import (
    HEURISTICS,
    BlockedQueens,
    Heuristic,
    SearchResult,
    astar,
    h_admissible,
    h_critical_rows,
    h_lost_cells,
    h_remaining,
)

HERE = Path(__file__).resolve().parent

EXPERIMENT_CONFIGS: List[Tuple[str, Heuristic, Optional[Heuristic]]] = [
    ("h1 remaining", h_remaining, None),
    ("h2 critical_rows", h_critical_rows, None),
    ("h3 lost_cells", h_lost_cells, None),
    ("h_adm", h_admissible, None),
    ("h_adm + barazim me h2", h_admissible, h_critical_rows),
]


def parse_cell(text: str):
    try:
        row, col = (int(part) for part in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' duhet te jete ne formen rresht,kolone (p.sh. 1,3)")
    return row - 1, col - 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("instance", nargs="?", help="file ASP me num(i). dhe block(i,j).")
    parser.add_argument("-n", type=int, help="madhesia e tabeles, kur nuk jepet file")
    parser.add_argument("-b", "--block", type=parse_cell, nargs="*", default=[],
                        help="qeliza te bllokuara rresht,kolone (1-indexed)")
    parser.add_argument("-H", "--heuristic", choices=[*HEURISTICS, "all"], default="admissible")
    parser.add_argument("-t", "--tie-breaker", choices=list(HEURISTICS),
                        help="heuristike dytesore per barazimet ne f")
    parser.add_argument("-a", "--all", action="store_true", help="gjej te gjitha zgjidhjet")
    parser.add_argument("--max-expansions", type=int, help="ndalo pas kaq nyjeve te zgjeruara")

    experiments = parser.add_argument_group("eksperimentet")
    experiments.add_argument("--experiments", action="store_true",
                             help="krahaso heuristikat ne instances/ dhe ne instanca te rastit, shkruaj results.md")
    experiments.add_argument("--sizes", type=int, nargs="*", default=[8, 10, 12, 14])
    experiments.add_argument("--densities", type=float, nargs="*", default=[0.1, 0.2])
    experiments.add_argument("--seed", type=int, default=7)
    experiments.add_argument("--all-max-n", type=int, default=10,
                             help="madhesia maksimale per menyren 'te gjitha zgjidhjet'")
    return parser


# Single instance


def run(problem: BlockedQueens, name: str, args: argparse.Namespace) -> SearchResult:
    tie_breaker = HEURISTICS[args.tie_breaker] if args.tie_breaker else None
    return astar(problem, HEURISTICS[name], tie_breaker=tie_breaker,
                 find_all=args.all, max_expansions=args.max_expansions)


def describe(result: SearchResult) -> str:
    return (
        f"te zgjeruara={result.expanded} te gjeneruara={result.generated} "
        f"te prera={result.pruned} frontier max={result.max_frontier} "
        f"koha={result.elapsed_seconds * 1000:.1f} ms"
        + (" (u arrit kufiri)" if result.limit_reached else "")
    )


def print_single(problem: BlockedQueens, name: str, result: SearchResult, find_all: bool) -> None:
    print(f"Heuristika: {name}")
    print(describe(result))
    if not result.solutions:
        print("Nuk u gjet zgjidhje." if result.limit_reached else "Instanca nuk ka zgjidhje.")
        return
    shown = result.solutions if find_all else result.solutions[:1]
    for index, solution in enumerate(shown, 1):
        print(f"\nZgjidhja {index}:")
        print(problem.render(solution))
        print(problem.solution_to_asp(solution))
    if find_all:
        print(f"\nGjithsej {len(result.solutions)} zgjidhje.")


def print_comparison(problem: BlockedQueens, args: argparse.Namespace) -> None:
    print(f"{'heuristika':<15}{'zgjidhje':>10}{'zgjeruara':>12}{'gjeneruara':>12}{'prera':>10}{'ms':>10}")
    for name in HEURISTICS:
        result = run(problem, name, args)
        found = str(len(result.solutions)) if args.all else ("po" if result.solutions else "jo")
        if result.limit_reached:
            found += "*"
        print(f"{name:<15}{found:>10}{result.expanded:>12}{result.generated:>12}"
              f"{result.pruned:>10}{result.elapsed_seconds * 1000:>10.1f}")
    print("\n* = u arrit kufiri --max-expansions")


def solve_instance(parser: argparse.ArgumentParser, args: argparse.Namespace) -> int:
    try:
        if args.instance:
            problem = BlockedQueens.from_file(args.instance)
        elif args.n is not None:
            problem = BlockedQueens.create(args.n, args.block)
        else:
            parser.error("jep nje file instance, -n, ose --experiments")
    except (OSError, ValueError) as error:
        print(f"Gabim: {error}", file=sys.stderr)
        return 2

    print(f"Tabela {problem.n}x{problem.n}, {len(problem.blocked)} qeliza te bllokuara (X):")
    print(problem.render())
    print()
    if args.heuristic == "all":
        print_comparison(problem, args)
    else:
        print_single(problem, args.heuristic, run(problem, args.heuristic, args), args.all)
    return 0


# Experiments


def random_instance(n: int, density: float, rng: random.Random) -> BlockedQueens:
    cells = [(row, col) for row in range(n) for col in range(n)]
    return BlockedQueens.create(n, rng.sample(cells, round(density * n * n)))


def experiment_instances(args: argparse.Namespace) -> List[Tuple[str, BlockedQueens]]:
    instances = [(path.stem, BlockedQueens.from_file(path)) for path in sorted((HERE / "instances").glob("*.lp"))]
    rng = random.Random(args.seed)
    for n in args.sizes:
        for density in args.densities:
            instances.append((f"random_{n}_{int(density * 100)}%", random_instance(n, density, rng)))
    return instances


def experiment_table(instances, find_all: bool, max_n: int, max_expansions: int) -> str:
    header = ["Instanca", "N", "X", "Heuristika", "Zgjidhje", "Zgjeruara", "Gjeneruara", "Prera", "ms"]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for name, problem in instances:
        if problem.n > max_n:
            continue
        for label, heuristic, tie_breaker in EXPERIMENT_CONFIGS:
            result = astar(problem, heuristic, tie_breaker=tie_breaker,
                           find_all=find_all, max_expansions=max_expansions)
            found = str(len(result.solutions)) if find_all else ("po" if result.solutions else "jo")
            if result.limit_reached:
                found += " (kufi)"
            row = [name, str(problem.n), str(len(problem.blocked)), label, found,
                   str(result.expanded), str(result.generated), str(result.pruned),
                   f"{result.elapsed_seconds * 1000:.1f}"]
            lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def run_experiments(args: argparse.Namespace) -> int:
    max_expansions = args.max_expansions or 200_000
    instances = experiment_instances(args)
    report = "\n\n".join([
        "# Rezultatet e eksperimenteve",
        f"Gjeneruar nga `python main.py --experiments` me seed={args.seed}, "
        f"kufi {max_expansions} nyje te zgjeruara. X = qeliza te bllokuara.",
        "## Zgjidhja e pare",
        experiment_table(instances, find_all=False, max_n=10**9, max_expansions=max_expansions),
        f"## Te gjitha zgjidhjet (N <= {args.all_max_n})",
        experiment_table(instances, find_all=True, max_n=args.all_max_n, max_expansions=max_expansions),
    ]) + "\n"
    print(report)
    (HERE / "results.md").write_text(report, encoding="utf-8")
    return 0


def main(argv: Optional[list] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.experiments:
        return run_experiments(args)
    return solve_instance(parser, args)


if __name__ == "__main__":
    sys.exit(main())
