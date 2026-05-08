"""Download raw Hugging Face datasets into data/raw.

Example:
    HF_ENDPOINT=https://hf-mirror.com uv run python scripts/download_raw_datasets.py \
        --dataset rjac/e-commerce-customer-support-qa \
        --output data/raw/support_qa/rjac_ecommerce_customer_support_qa
"""

from __future__ import annotations

import argparse
from pathlib import Path

from datasets import load_dataset


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""

    parser = argparse.ArgumentParser(description="Download a Hugging Face dataset to disk.")
    parser.add_argument("--dataset", required=True, help="Hugging Face dataset id.")
    parser.add_argument("--output", required=True, help="Output directory under data/raw.")
    parser.add_argument("--split", default=None, help="Optional split name to save.")
    return parser.parse_args()


def main() -> None:
    """Download and save a dataset in Hugging Face disk format."""

    args = parse_args()
    output_dir = Path(args.output)
    output_dir.parent.mkdir(parents=True, exist_ok=True)

    dataset = load_dataset(args.dataset)
    if args.split:
        dataset[args.split].save_to_disk(str(output_dir))
    else:
        dataset.save_to_disk(str(output_dir))

    print(f"Saved {args.dataset} to {output_dir}")


if __name__ == "__main__":
    main()
