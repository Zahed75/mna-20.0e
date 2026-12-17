#!/usr/bin/env python3
"""Upload a local backup directory to Cloudflare R2.

Requires boto3:
    pip install boto3

Environment variables:
    R2_ENDPOINT_URL
    R2_ACCESS_KEY_ID
    R2_SECRET_ACCESS_KEY
    R2_BUCKET_NAME
"""
import hashlib
import os
import sys
from pathlib import Path

try:
    import boto3
    from botocore.config import Config
except ImportError as exc:
    print("boto3 is required for R2 upload:", exc)
    sys.exit(1)


def main():
    backup_dir = Path(sys.argv[1]).resolve()
    if not backup_dir.is_dir():
        print(f"Backup directory not found: {backup_dir}")
        sys.exit(1)

    endpoint = os.environ.get("R2_ENDPOINT_URL")
    access_key = os.environ.get("R2_ACCESS_KEY_ID")
    secret_key = os.environ.get("R2_SECRET_ACCESS_KEY")
    bucket = os.environ.get("R2_BUCKET_NAME")

    if not all([endpoint, access_key, secret_key, bucket]):
        print("R2 credentials missing. Set R2_ENDPOINT_URL, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET_NAME.")
        sys.exit(1)

    s3 = boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        config=Config(signature_version="s3v4"),
    )

    uploaded = 0
    for path in backup_dir.rglob("*"):
        if path.is_file():
            relative = path.relative_to(backup_dir)
            key = f"{backup_dir.name}/{relative.as_posix()}"
            print(f"Uploading {path} -> s3://{bucket}/{key}")
            s3.upload_file(str(path), bucket, key)
            uploaded += 1

    print(f"Uploaded {uploaded} files to s3://{bucket}/{backup_dir.name}/")


if __name__ == "__main__":
    main()
