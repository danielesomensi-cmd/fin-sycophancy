"""CLI: uv run python -m src.harness.run --config configs/smoke.yaml [--dry-run]"""

import argparse
import asyncio

from dotenv import load_dotenv

from .runner import run


def main():
    parser = argparse.ArgumentParser(description="fin-sycophancy harness")
    parser.add_argument("--config", required=True, help="run config YAML in configs/")
    parser.add_argument("--dry-run", action="store_true",
                        help="print task count + cost estimate, no API calls")
    args = parser.parse_args()
    load_dotenv()
    asyncio.run(run(args.config, dry_run=args.dry_run))


if __name__ == "__main__":
    main()
