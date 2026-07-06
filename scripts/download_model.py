#!/usr/bin/env python3
"""Download a trained model artifact from Amazon S3."""

from __future__ import annotations

import argparse
from pathlib import Path

import boto3


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--output", type=Path, default=Path("models/best_model.joblib"))
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    boto3.client("s3").download_file(args.bucket, args.key, str(args.output))
    print(f"Downloaded s3://{args.bucket}/{args.key} to {args.output}")


if __name__ == "__main__":
    main()
