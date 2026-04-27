#!/usr/bin/env python3
"""Extract Mirage 7 Unity TextAsset localization files into a working folder."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

import UnityPy


LANGS = {"ENG", "FR", "ITA", "DE", "SPA"}
CANONICAL_BUNDLE_FRAGMENT = "defaultlocalgroup_assets_all"
KEY_LINE_RE = re.compile(r"^\{([^}]+)\}(.*)$")


def decode_script(raw: bytes | str) -> str:
    if isinstance(raw, bytes):
        return raw.decode("utf-8-sig", errors="replace")
    return str(raw)


def language_from_name(name: str) -> str:
    if "_" not in name:
        return ""
    suffix = name.rsplit("_", 1)[-1]
    return suffix if suffix in LANGS else ""


def category_from_name(name: str) -> str:
    base = name.rsplit("_", 1)[0] if "_" in name else name
    lowered = base.lower()
    if "menu" in lowered or "keyhints" in lowered or "leveltitles" in lowered or "mapnames" in lowered:
        return "ui"
    if "tutorial" in lowered or "suggestions" in lowered:
        return "tutorial"
    if "objective" in lowered:
        return "objectives"
    if "collectible" in lowered or "description" in lowered:
        return "items_and_examine"
    if "lore" in lowered or "diary" in lowered:
        return "lore"
    if "gameplay" in lowered:
        return "system_barks"
    return "dialogue_or_scene"


def count_records(text: str) -> int:
    return sum(1 for line in text.splitlines() if line.strip() == "{RECORD}")


def count_translatable_lines(text: str) -> int:
    count = 0
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped == "{RECORD}":
            continue
        if stripped.startswith("{") and "}" in stripped:
            continue
        if stripped.startswith("//"):
            continue
        count += 1
    return count


def safe_name(name: str) -> str:
    return "".join(ch if ch.isalnum() or ch in " ._-" else "_" for ch in name).strip()


def parse_segments(asset_name: str, text: str) -> list[dict[str, object]]:
    segments: list[dict[str, object]] = []
    record_index = 0
    current_key: str | None = None
    current_comment = ""
    value_lines: list[str] = []

    def flush() -> None:
        nonlocal current_key, current_comment, value_lines
        if current_key is None:
            return
        source_text = "\n".join(value_lines).strip("\n")
        segments.append(
            {
                "stable_id": f"{asset_name}#{record_index:04d}.{current_key}",
                "asset": asset_name,
                "record_index": record_index,
                "field_key": current_key,
                "source_text": source_text,
                "comment": current_comment.strip(),
                "needs_translation": bool(source_text.strip()),
            }
        )
        current_key = None
        current_comment = ""
        value_lines = []

    for raw_line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = raw_line.rstrip("\n")
        if line.strip() == "{RECORD}":
            flush()
            record_index += 1
            continue
        match = KEY_LINE_RE.match(line.strip())
        if match:
            flush()
            current_key = match.group(1)
            current_comment = match.group(2)
            continue
        if current_key is not None:
            value_lines.append(line)
    flush()
    return segments


def extract(root: Path, out_dir: Path) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    bundle_dir = root / "Mirage7_Data" / "StreamingAssets" / "aa" / "StandaloneWindows"
    bundles = sorted(bundle_dir.glob("*.bundle"))
    by_name: dict[str, dict[str, object]] = {}
    duplicates: dict[str, list[str]] = defaultdict(list)

    for bundle in bundles:
        env = UnityPy.load(str(bundle))
        for obj in env.objects:
            if obj.type.name != "TextAsset":
                continue
            data = obj.read()
            name = getattr(data, "name", "") or getattr(data, "m_Name", "")
            if not name:
                continue
            lang = language_from_name(name)
            if not lang:
                continue
            text = decode_script(data.m_Script)
            key = name
            duplicates[key].append(bundle.name)
            existing = by_name.get(key)
            prefer_new = existing is None or (
                CANONICAL_BUNDLE_FRAGMENT in bundle.name
                and CANONICAL_BUNDLE_FRAGMENT not in str(existing["source_bundle"])
            )
            if prefer_new:
                by_name[key] = {
                    "name": name,
                    "language": lang,
                    "category": category_from_name(name),
                    "source_bundle": bundle.name,
                    "chars": len(text),
                    "records": count_records(text),
                    "translatable_line_estimate": count_translatable_lines(text),
                    "text": text,
                }

    out_dir.mkdir(parents=True, exist_ok=True)
    text_dir = out_dir / "textassets"
    text_dir.mkdir(parents=True, exist_ok=True)

    manifest: list[dict[str, object]] = []
    for name, row in sorted(by_name.items(), key=lambda item: (item[1]["language"], item[0].lower())):
        language = str(row["language"])
        lang_dir = text_dir / language
        lang_dir.mkdir(parents=True, exist_ok=True)
        path = lang_dir / f"{safe_name(name)}.txt"
        path.write_text(str(row["text"]).replace("\r\n", "\n").replace("\r", "\n"), encoding="utf-8")
        manifest.append(
            {
                "name": name,
                "language": language,
                "category": row["category"],
                "source_bundle": row["source_bundle"],
                "output_path": path.relative_to(root).as_posix(),
                "chars": row["chars"],
                "records": row["records"],
                "translatable_line_estimate": row["translatable_line_estimate"],
                "duplicate_bundle_count": len(set(duplicates[name])),
            }
        )

    duplicate_rows = [
        {
            "name": name,
            "bundle_count": len(set(bundle_names)),
            "bundles": sorted(set(bundle_names)),
        }
        for name, bundle_names in sorted(duplicates.items())
    ]
    return manifest, duplicate_rows


def write_outputs(root: Path, out_dir: Path, manifest: list[dict[str, object]], duplicates: list[dict[str, object]]) -> None:
    manifest_json = out_dir / "textasset_manifest.json"
    manifest_json.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    manifest_tsv = out_dir / "textasset_manifest.tsv"
    with manifest_tsv.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(manifest[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(manifest)

    duplicate_json = out_dir / "textasset_duplicates.json"
    duplicate_json.write_text(json.dumps(duplicates, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    segments: list[dict[str, object]] = []
    for row in manifest:
        if row["language"] != "ENG":
            continue
        text_path = root / str(row["output_path"])
        segments.extend(parse_segments(str(row["name"]), text_path.read_text(encoding="utf-8")))

    segments_tsv = out_dir / "english_segments.tsv"
    if segments:
        with segments_tsv.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(segments[0].keys()), delimiter="\t")
            writer.writeheader()
            writer.writerows(segments)

    eng_rows = [row for row in manifest if row["language"] == "ENG"]
    summary = {
        "root": str(root),
        "total_textassets": len(manifest),
        "languages": sorted({str(row["language"]) for row in manifest}),
        "english_textassets": len(eng_rows),
        "english_records": sum(int(row["records"]) for row in eng_rows),
        "english_translatable_line_estimate": sum(int(row["translatable_line_estimate"]) for row in eng_rows),
        "english_segments": len(segments),
        "english_segments_needing_translation": sum(1 for segment in segments if segment["needs_translation"]),
        "canonical_bundle": next(
            (row["source_bundle"] for row in manifest if CANONICAL_BUNDLE_FRAGMENT in str(row["source_bundle"])),
            None,
        ),
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Game root directory.")
    parser.add_argument("--out", default="working/source_text", help="Output directory.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    out_dir = (root / args.out).resolve()
    manifest, duplicates = extract(root, out_dir)
    if not manifest:
        raise SystemExit("No localization TextAsset files were found.")
    write_outputs(root, out_dir, manifest, duplicates)
    print(f"Extracted {len(manifest)} TextAssets to {out_dir}")
    print(f"English records: {sum(int(row['records']) for row in manifest if row['language'] == 'ENG')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
