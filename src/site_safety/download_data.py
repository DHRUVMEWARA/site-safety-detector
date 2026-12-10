"""Download dataset A (Roboflow Universe: computer-vision/worker-safety) in YOLO format.

Usage:  python src/site_safety/download_data.py [--version N]

Needs ROBOFLOW_API_KEY in .env (git-ignored). Saves to data/raw/worker-safety/.
Calls Roboflow's REST API directly and fails loudly if no files arrive.
Dataset page: https://universe.roboflow.com/computer-vision/worker-safety
"""
import argparse
import os
import sys
import time
import zipfile
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
WORKSPACE, PROJECT = "computer-vision", "worker-safety"
API = "https://api.roboflow.com"


def get_link(version: int, fmt: str, key: str) -> str:
    url = f"{API}/{WORKSPACE}/{PROJECT}/{version}/{fmt}"
    for _ in range(24):  # exports can take a moment to generate
        r = requests.get(url, params={"api_key": key}, timeout=60)
        if r.status_code != 200:
            sys.exit(f"Roboflow API returned {r.status_code}: {r.text[:300]}")
        body = r.json()
        export = body.get("export") or {}
        if export.get("link"):
            return export["link"]
        print("Export not ready yet, waiting 5s...")
        time.sleep(5)
    sys.exit(f"No download link after 2 minutes. Response keys: {list(body)}; "
             f"export: { {k: v for k, v in export.items() if k != 'link'} }")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", type=int, default=1, help="Roboflow dataset version (default 1)")
    ap.add_argument("--format", default="yolov8")
    ap.add_argument("--dest", type=Path, default=ROOT / "data" / "raw" / PROJECT)
    args = ap.parse_args()

    load_dotenv(ROOT / ".env")
    key = os.getenv("ROBOFLOW_API_KEY")
    if not key:
        sys.exit("ROBOFLOW_API_KEY is missing: add `ROBOFLOW_API_KEY=...` to .env")

    link = get_link(args.version, args.format, key)
    args.dest.mkdir(parents=True, exist_ok=True)
    zip_path = args.dest / "roboflow.zip"
    done = 0
    with requests.get(link, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        total = int(resp.headers.get("content-length", 0))
        with open(zip_path, "wb") as f:
            for chunk in resp.iter_content(1 << 20):
                f.write(chunk)
                done += len(chunk)
                print(f"\rDownloaded {done / 1e6:.0f} of {total / 1e6:.0f} MB", end="", flush=True)
    print()
    try:
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(args.dest)
    except zipfile.BadZipFile:
        sys.exit(f"Downloaded file is not a valid zip ({done} bytes). Try again, or check your connection.")
    zip_path.unlink()

    if not (args.dest / "data.yaml").exists():
        sys.exit(f"Download finished but data.yaml is missing in {args.dest}. Check the folder contents.")
    n = sum(1 for p in args.dest.rglob("*") if p.is_file())
    print(f"Saved {n} files to {args.dest}")


if __name__ == "__main__":
    main()
