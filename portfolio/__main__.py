"""Run the full portfolio or a single case with an explicit random seed."""

import argparse
import json
from pathlib import Path

from . import adoption, behavioral, digital_twin, funnel, publishing

CASES = {
    "application-funnel": funnel.run,
    "digital-adoption": adoption.run,
    "publishing-windows": publishing.run,
    "behavioral-simulation": behavioral.run,
    "digital-twin": digital_twin.run,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    if args.seed < 0:
        parser.error("--seed must be nonnegative")

    selected = [args.case] if args.case else list(CASES)
    for case in selected:
        destination = args.out / case
        destination.mkdir(parents=True, exist_ok=True)
        summary = {"data": "synthetic", "seed": args.seed}
        summary.update(CASES[case](args.seed, destination))
        (destination / "summary.json").write_text(
            json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
        print(f"{case}: {destination / 'summary.json'}")


if __name__ == "__main__":
    main()
