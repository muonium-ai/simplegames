"""Compare Minesweeper solvers on matching expert boards."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
from statistics import mean

from .rounds import mine_game, run_round, STRATEGIES


def compare(seed, count, strategies=STRATEGIES, progress=None):
    if count < 1:
        raise ValueError("Choose at least one board")
    rows = []
    for index in range(count):
        # Rotate run order to distribute warm-up effects.
        offset = index % len(strategies)
        for name in strategies[offset:] + strategies[:offset]:
            result = run_round(mine_game(name), seed + index, name, center=True)
            rows.append(asdict(result))
            if progress:
                progress(len(rows), count * len(strategies))
    summary = []
    for name in strategies:
        runs = [row for row in rows if row["solver"] == name]
        wins = sum(r["outcome"] == "WIN" for r in runs)
        summary.append(dict(solver=name, wins=wins, games=count, win_rate=wins / count,
                            opened=mean(r["metrics"]["opened"] for r in runs),
                            moves=mean(r["metrics"]["moves"] for r in runs),
                            ms=mean(r["elapsed"] for r in runs) * 1000))
    summary.sort(key=lambda r: (-r["wins"], -r["opened"]))
    return dict(seed=seed, count=count, opening="center", summary=summary, runs=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42, help="first seed in a consecutive range")
    parser.add_argument("--rounds", type=int, default=20, help="boards per solver")
    parser.add_argument("--solvers", choices=STRATEGIES, nargs="+", default=STRATEGIES)
    parser.add_argument("--output", type=Path, help="write per-round metrics and summary to a new JSON file")
    args = parser.parse_args()
    if args.rounds < 1 or len(set(args.solvers)) != len(args.solvers):
        parser.error("Use a positive round count and distinct solvers")
    result = compare(args.seed, args.rounds, args.solvers)
    print(f"Expert 30 x 16 / 99 mines    Center opening    Seeds {args.seed} to {args.seed+args.rounds-1}")
    print("Solver             Wins      Win rate    Avg open    Avg moves    Mean ms")
    for row in result["summary"]:
        wins = f"{row['wins']}/{row['games']}"
        print(f"{row['solver']:<18} {wins:<10}{row['win_rate']:>8.1%}  {row['opened']:>10.1f}"
              f"   {row['moves']:>10.1f}   {row['ms']:>8.2f}")
    if args.output:
        try:
            with args.output.open("x", encoding="utf-8") as file:
                json.dump(result, file, indent=2)
        except OSError as error:
            parser.error(str(error))


if __name__ == "__main__":
    main()
