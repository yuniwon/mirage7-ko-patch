#!/usr/bin/env python3
"""Patch Mirage 7 Addressables TextAssets in-place for local Korean playtest."""

from __future__ import annotations

import argparse
import base64
import json
import shutil
import time
from pathlib import Path

import UnityPy


def normalize_text(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def load_korean_assets(textasset_dir: Path) -> dict[str, str]:
    replacements: dict[str, str] = {}
    for path in sorted(textasset_dir.glob("*_KOR.txt")):
        name = path.stem
        if not name.endswith("_KOR"):
            continue
        eng_name = f"{name[:-4]}_ENG"
        replacements[eng_name] = normalize_text(path.read_text(encoding="utf-8"))
    if not replacements:
        raise SystemExit(f"No Korean TextAssets found in {textasset_dir}")
    return replacements


def patch_bundle(bundle: Path, replacements: dict[str, str]) -> list[str]:
    env = UnityPy.load(str(bundle))
    patched: list[str] = []
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        name = getattr(data, "name", "") or getattr(data, "m_Name", "")
        replacement = replacements.get(name)
        if replacement is None:
            continue
        if normalize_text(str(data.m_Script)) == replacement:
            continue
        data.m_Script = replacement
        data.save()
        patched.append(name)

    if patched:
        bundle.write_bytes(env.file.save())
    return patched


def verify_bundle(bundle: Path, replacements: dict[str, str], expected_names: set[str]) -> list[str]:
    env = UnityPy.load(str(bundle))
    verified: set[str] = set()
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        name = getattr(data, "name", "") or getattr(data, "m_Name", "")
        if name in expected_names and normalize_text(str(data.m_Script)) == replacements[name]:
            verified.add(name)
    return sorted(expected_names - verified)


def bundle_hash_from_name(bundle: Path) -> str:
    name = bundle.stem
    if "_" not in name:
        raise ValueError(f"Cannot infer catalog hash from bundle name: {bundle.name}")
    return name.rsplit("_", 1)[-1]


def update_catalog(catalog_path: Path, patched_bundles: list[Path]) -> list[dict[str, object]]:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8-sig"))
    extra = base64.b64decode(catalog["m_ExtraDataString"])
    request_options_type = b"UnityEngine.ResourceManagement.ResourceProviders.AssetBundleRequestOptions"
    bundle_by_hash = {bundle_hash_from_name(bundle): bundle for bundle in patched_bundles}
    updates: list[dict[str, object]] = []
    output = bytearray()
    cursor = 0

    while True:
        index = extra.find(request_options_type, cursor)
        if index == -1:
            output.extend(extra[cursor:])
            break

        length_offset = index + len(request_options_type)
        if length_offset + 4 > len(extra):
            raise SystemExit("Malformed catalog extra data near AssetBundleRequestOptions.")

        json_length = int.from_bytes(extra[length_offset : length_offset + 4], "little")
        json_start = length_offset + 4
        json_end = json_start + json_length
        if json_end > len(extra):
            raise SystemExit("Malformed catalog extra data: JSON payload exceeds extra data length.")

        output.extend(extra[cursor : length_offset])
        payload = extra[json_start:json_end].decode("utf-16le")
        options = json.loads(payload)
        bundle = bundle_by_hash.get(options.get("m_Hash", ""))
        if bundle is None:
            output.extend(extra[length_offset:json_end])
        else:
            options["m_Crc"] = 0
            options["m_BundleSize"] = bundle.stat().st_size
            if "m_UseCrcForCachedBundles" in options:
                options["m_UseCrcForCachedBundles"] = False
            patched_payload = json.dumps(options, separators=(",", ":"), ensure_ascii=False).encode("utf-16le")
            output.extend(len(patched_payload).to_bytes(4, "little"))
            output.extend(patched_payload)
            updates.append({"bundle": str(bundle), "hash": options["m_Hash"], "crc": 0, "size": options["m_BundleSize"]})
        cursor = json_end

    missing = sorted(set(bundle_by_hash) - {str(update["hash"]) for update in updates})
    if missing:
        raise SystemExit(f"Catalog entries not found for bundle hashes: {missing}")

    catalog["m_ExtraDataString"] = base64.b64encode(bytes(output)).decode("ascii")
    catalog_path.write_text(json.dumps(catalog, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    return updates


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-root", default=r"C:\Games\Mirage 7")
    parser.add_argument("--textassets", default="working/ko/textassets")
    parser.add_argument("--backup-root", default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    repo_root = Path.cwd()
    game_root = Path(args.game_root).resolve()
    textasset_dir = (repo_root / args.textassets).resolve()
    bundle_dir = game_root / "Mirage7_Data" / "StreamingAssets" / "aa" / "StandaloneWindows"
    catalog_path = game_root / "Mirage7_Data" / "StreamingAssets" / "aa" / "catalog.json"
    if not bundle_dir.exists():
        raise SystemExit(f"Bundle directory not found: {bundle_dir}")
    if not catalog_path.exists():
        raise SystemExit(f"Addressables catalog not found: {catalog_path}")

    replacements = load_korean_assets(textasset_dir)
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    backup_root = Path(args.backup_root).resolve() if args.backup_root else game_root / "_ko_patch_backup" / timestamp
    changed: list[dict[str, object]] = []
    patched_bundles: list[Path] = []

    for bundle in sorted(bundle_dir.glob("*.bundle")):
        env = UnityPy.load(str(bundle))
        names = []
        for obj in env.objects:
            if obj.type.name != "TextAsset":
                continue
            data = obj.read()
            name = getattr(data, "name", "") or getattr(data, "m_Name", "")
            if name in replacements:
                names.append(name)
        if not names:
            continue

        if args.dry_run:
            changed.append({"bundle": str(bundle), "assets": sorted(names), "dry_run": True})
            continue

        backup_path = backup_root / bundle.relative_to(game_root)
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        if not backup_path.exists():
            shutil.copy2(bundle, backup_path)

        patched = patch_bundle(bundle, replacements)
        missing = verify_bundle(bundle, replacements, set(names))
        if missing:
            raise SystemExit(f"Verification failed for {bundle.name}: {missing}")
        changed.append({"bundle": str(bundle), "backup": str(backup_path), "assets": sorted(names), "patched": sorted(patched)})
        patched_bundles.append(bundle)

    if not changed:
        raise SystemExit("No matching English TextAssets found in bundles.")

    if not args.dry_run:
        catalog_backup_path = backup_root / catalog_path.relative_to(game_root)
        catalog_backup_path.parent.mkdir(parents=True, exist_ok=True)
        if not catalog_backup_path.exists():
            shutil.copy2(catalog_path, catalog_backup_path)
        catalog_updates = update_catalog(catalog_path, patched_bundles)
        changed.append({"catalog": str(catalog_path), "backup": str(catalog_backup_path), "updates": catalog_updates})
        backup_root.mkdir(parents=True, exist_ok=True)
        manifest_path = backup_root / "patch_manifest.json"
        manifest_path.write_text(json.dumps(changed, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({"backup_root": None if args.dry_run else str(backup_root), "bundles": len(changed) if args.dry_run else len(patched_bundles)}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
