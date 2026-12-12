#!/usr/bin/env python3
"""Create a SHA-256 manifest for public data and Markdown articles."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDED = [ROOT / "data", ROOT / "src" / "content" / "articles"]
OUTPUT = ROOT / "data" / "integrity-manifest.json"


def main() -> None:
    entries = []
    for folder in INCLUDED:
        if not folder.exists():
            continue
        for path in sorted(p for p in folder.rglob("*") if p.is_file() and p != OUTPUT):
            entries.append({
                "path": path.relative_to(ROOT).as_posix(),
                "algorithm": "sha256",
                "digest": hashlib.sha256(path.read_bytes()).hexdigest(),
            })
    OUTPUT.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(entries)} SHA-256 digest(s).")


if __name__ == "__main__":
    main()
