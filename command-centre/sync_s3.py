"""Copy every file in command-centre/inventory.json to the team bucket, then verify.

    python3 -I command-centre/sync_s3.py --bucket NAME [--profile NAME] [--dry-run]

Run `uv run command-centre/build.py` first so the inventory is current.

A file is skipped only when the copy in the bucket has the same size and the same SHA-256
(stored with the object as `sha256` metadata when we uploaded it). Anything else is uploaded
again, so a file that changed without changing length is still replaced. Before each upload the
local file is hashed again and must match the inventory. Each upload also asks S3 to check a
SHA-256 of the bytes it received, so a corrupted transfer fails. At the end every object's size
and SHA-256 are read back from the bucket and compared.

Nothing is ever deleted from the bucket; replaced files stay as older versions.
Standard library only; needs the AWS CLI.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent


def aws(args: list[str], profile: str | None, capture: bool = True) -> str:
    cmd = ["aws", *args]
    if profile:
        cmd += ["--profile", profile]
    res = subprocess.run(cmd, check=True, text=True, capture_output=capture)
    return res.stdout if capture else ""


def remote_sizes(bucket: str, profile: str | None) -> dict[str, int]:
    out: dict[str, int] = {}
    token = None
    while True:
        args = ["s3api", "list-objects-v2", "--bucket", bucket, "--output", "json", "--no-paginate"]
        if token:
            args += ["--continuation-token", token]
        page = json.loads(aws(args, profile) or "{}")
        for obj in page.get("Contents", []):
            out[obj["Key"]] = obj["Size"]
        token = page.get("NextContinuationToken")
        if not token:
            return out


def remote_sha256(bucket: str, profile: str | None, keys: list[str]) -> dict[str, str | None]:
    """The sha256 we stored with each object, read back from the bucket."""

    def one(key: str) -> tuple[str, str | None]:
        for attempt in range(4):  # a dropped connection should not sink the whole check
            try:
                head = json.loads(aws(["s3api", "head-object", "--bucket", bucket, "--key", key, "--output", "json"], profile))
                return key, (head.get("Metadata") or {}).get("sha256")
            except subprocess.CalledProcessError:
                if attempt == 3:
                    raise
                time.sleep(2 * (attempt + 1))
        return key, None

    with ThreadPoolExecutor(max_workers=8) as pool:
        return dict(pool.map(one, keys))


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def compare(files: list[dict], bucket: str, profile: str | None) -> tuple[list[dict], list[dict], list[dict]]:
    """Split the inventory into (matching, missing, different) against the bucket."""
    sizes = remote_sizes(bucket, profile)
    missing = [f for f in files if f["key"] not in sizes]
    present = [f for f in files if f["key"] in sizes]
    hashes = remote_sha256(bucket, profile, [f["key"] for f in present if sizes[f["key"]] == f["size"]])
    same = [f for f in present if sizes[f["key"]] == f["size"] and hashes.get(f["key"]) == f["sha256"]]
    same_keys = {f["key"] for f in same}
    different = [f for f in present if f["key"] not in same_keys]
    return same, missing, different


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--profile")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    files = json.loads((HERE / "inventory.json").read_text())["files"]
    same, missing, different = compare(files, args.bucket, args.profile)
    todo = missing + different
    total = sum(f["size"] for f in todo)
    print(f"{len(files)} files in the inventory: {len(same)} already there, "
          f"{len(missing)} new, {len(different)} changed ({total / 1e6:.0f} MB to upload)")
    if args.dry_run:
        for f in todo:
            print("  would upload", f["key"])
        return 0

    for i, f in enumerate(todo, 1):
        print(f"[{i}/{len(todo)}] {f['key']} ({f['size'] / 1e6:.1f} MB)", flush=True)
        local = REPO / f["local"]
        if sha256_of(local) != f["sha256"]:
            print(f"  {f['local']} changed since the inventory was built. Run build.py again.", file=sys.stderr)
            return 1
        aws(["s3", "cp", str(local), f"s3://{args.bucket}/{f['key']}",
             "--checksum-algorithm", "SHA256", "--content-type", f["type"],
             "--metadata", f"sha256={f['sha256']}", "--only-show-errors"], args.profile, capture=False)

    same, missing, different = compare(files, args.bucket, args.profile)
    print(f"verified: {len(same)} match in size and SHA-256, {len(missing)} missing, {len(different)} different")
    for f in missing + different:
        print("  problem:", f["key"], file=sys.stderr)
    return 1 if (missing or different) else 0


if __name__ == "__main__":
    sys.exit(main())
