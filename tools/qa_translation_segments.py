#!/usr/bin/env python3
"""QA checks for Mirage 7 Korean translation segment TSV files."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


TAG_RE = re.compile(r"<[^>]+>")
PLACEHOLDER_RE = re.compile(r"%")


REQUIRED_COLUMNS = {
    "stable_id",
    "asset",
    "record_index",
    "field_key",
    "source_text",
    "ko_text",
}


GLOSSARY_TERMS = {
    "Nadira": "나디라",
    "Jiji": "지지",
    "Rasha": "라샤",
    "Taishma": "타이슈마",
    "Aranya": "아란야",
    "Asim": "아심",
    "Vizier": "재상",
    "Project Mirage": "프로젝트 미라지",
    "Subject": "피험자",
    "Waterleaf": "물잎풀",
    "Waterleaves": "물잎풀",
    "Canteen": "수통",
    "Sandigger": "샌디거",
    "Celestial Chanter": "천상의 찬터",
    "Temple of Aranya": "아란야 사원",
    "Oasis of Jala": "잘라의 오아시스",
    "Palace of the Moon": "달의 궁전",
    "Moon Palace": "달의 궁전",
}


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None:
            raise SystemExit("Input TSV has no header.")
        missing = REQUIRED_COLUMNS.difference(reader.fieldnames)
        if missing:
            raise SystemExit(f"Input TSV missing columns: {', '.join(sorted(missing))}")
        return list(reader)


def find_issues(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    seen: set[str] = set()

    for row in rows:
        sid = row["stable_id"]
        source = row["source_text"]
        ko = row["ko_text"]
        if sid in seen:
            issues.append({"stable_id": sid, "code": "duplicate_id", "detail": "stable_id appears more than once"})
        seen.add(sid)

        if source.strip() and not ko.strip():
            issues.append({"stable_id": sid, "code": "missing_translation", "detail": "source has text but ko_text is empty"})

        if row["field_key"] == "id" and ko != source:
            issues.append(
                {
                    "stable_id": sid,
                    "code": "structural_id_changed",
                    "detail": "field_key=id must keep the original identifier",
                }
            )

        source_tags = TAG_RE.findall(source)
        ko_tags = TAG_RE.findall(ko)
        if source_tags != ko_tags:
            issues.append(
                {
                    "stable_id": sid,
                    "code": "tag_mismatch",
                    "detail": f"source_tags={source_tags} ko_tags={ko_tags}",
                }
            )

        if len(PLACEHOLDER_RE.findall(source)) != len(PLACEHOLDER_RE.findall(ko)):
            issues.append(
                {
                    "stable_id": sid,
                    "code": "placeholder_mismatch",
                    "detail": "percent placeholder count differs",
                }
            )

        if row["field_key"] == "id":
            continue

        for source_term, ko_term in GLOSSARY_TERMS.items():
            if source_term in source and ko_term not in ko:
                issues.append(
                    {
                        "stable_id": sid,
                        "code": "glossary_missing",
                        "detail": f"expected Korean term '{ko_term}' for '{source_term}'",
                    }
                )
    return issues


def write_issues(path: Path, issues: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["stable_id", "code", "detail"], delimiter="\t")
        writer.writeheader()
        writer.writerows(issues)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Korean segment TSV")
    parser.add_argument("--out", default="qa/translation_issues.tsv", help="Issue report TSV")
    args = parser.parse_args()

    rows = read_rows(Path(args.input))
    issues = find_issues(rows)
    write_issues(Path(args.out), issues)
    print(f"rows={len(rows)} issues={len(issues)} report={args.out}")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
