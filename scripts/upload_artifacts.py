#!/usr/bin/env python3
"""Upload model and evaluation artifacts to Amazon S3."""

from __future__ import annotations

import argparse
from pathlib import Path

import boto3


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--prefix", default="subjective-answer-evaluator")
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()

    s3 = boto3.client("s3")
    for path in args.paths:
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(path)
        key = f"{args.prefix.rstrip('/')}/{path.as_posix()}"
        s3.upload_file(str(path), args.bucket, key)
        print(f"Uploaded s3://{args.bucket}/{key}")


if __name__ == "__main__":
    main()
