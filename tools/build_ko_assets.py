#!/usr/bin/env python3
"""Rebuild Mirage 7 Korean TextAsset files from a segment TSV."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def build_assets(rows: list[dict[str, str]], out_dir: Path) -> None:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[row["asset"]].append(row)

    out_dir.mkdir(parents=True, exist_ok=True)
    for asset, asset_rows in sorted(grouped.items()):
        # Preserve source order within each asset. Some in-game parsers and UI
        # flows can be order-sensitive even when the format is key/value-like.
        current_record: str | None = None
        lines: list[str] = []
        for row in asset_rows:
            record = row["record_index"]
            if record != current_record:
                if lines:
                    lines.append("")
                lines.append("{RECORD}")
                current_record = record
            comment = row.get("comment", "")
            suffix = f" {comment}" if comment else ""
            lines.append(f"{{{row['field_key']}}}{suffix}")
            lines.extend(row["ko_text"].splitlines() or [""])
        output_name = asset.replace("_ENG", "_KOR") + ".txt"
        (out_dir / output_name).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("segments", help="Korean segment TSV")
    parser.add_argument("--out", default="working/ko/textassets", help="Output directory for KOR text assets")
    args = parser.parse_args()

    rows = read_rows(Path(args.segments))
    build_assets(rows, Path(args.out))
    print(f"built {len({row['asset'] for row in rows})} assets into {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
