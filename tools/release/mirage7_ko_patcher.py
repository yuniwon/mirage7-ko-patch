#!/usr/bin/env python3
"""Mirage 7 Korean patch installer.

This installer patches local Unity TextAssets in the user's own Mirage 7
installation. It does not contain or distribute original game assets.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

import UnityPy


PATCH_VERSION = "0.1.0-playtest.1"
PATCH_MARKER = "_mirage7_ko_patch_manifest.json"


def configure_console() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass


def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def find_payload_dir() -> Path:
    candidates = [
        app_dir() / "payload",
        Path.cwd() / "payload",
        Path(__file__).resolve().parents[2] / "release_payload",
    ]
    for candidate in candidates:
        if (candidate / "textassets").exists():
            return candidate
    raise SystemExit("payload 폴더를 찾을 수 없습니다. 압축을 푼 폴더 구조를 유지한 채 실행해주세요.")


def normalize_text(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def load_korean_assets(textasset_dir: Path) -> dict[str, str]:
    replacements: dict[str, str] = {}
    for path in sorted(textasset_dir.glob("*_KOR.txt")):
        name = path.stem
        if name.endswith("_KOR"):
            replacements[f"{name[:-4]}_ENG"] = normalize_text(path.read_text(encoding="utf-8"))
    if not replacements:
        raise SystemExit(f"한국어 TextAsset을 찾을 수 없습니다: {textasset_dir}")
    return replacements


def denormalize_text(text: str, original: str) -> str:
    if "\r\n" in original:
        return text.replace("\n", "\r\n")
    return text


def find_textasset_names(path: Path, replacements: dict[str, str]) -> list[str]:
    env = UnityPy.load(str(path))
    names: list[str] = []
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        name = getattr(data, "name", "") or getattr(data, "m_Name", "")
        if name in replacements:
            names.append(name)
    return names


def patch_unity_file(path: Path, replacements: dict[str, str]) -> list[str]:
    env = UnityPy.load(str(path))
    patched: list[str] = []
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        name = getattr(data, "name", "") or getattr(data, "m_Name", "")
        replacement = replacements.get(name)
        if replacement is None:
            continue
        original = str(data.m_Script)
        if normalize_text(original) == replacement:
            continue
        data.m_Script = denormalize_text(replacement, original)
        data.save()
        patched.append(name)
    if patched:
        path.write_bytes(env.file.save())
    return patched


def verify_unity_file(path: Path, replacements: dict[str, str], expected_names: set[str]) -> list[str]:
    env = UnityPy.load(str(path))
    verified: set[str] = set()
    for obj in env.objects:
        if obj.type.name != "TextAsset":
            continue
        data = obj.read()
        name = getattr(data, "name", "") or getattr(data, "m_Name", "")
        if name in expected_names and normalize_text(str(data.m_Script)) == replacements[name]:
            verified.add(name)
    return sorted(expected_names - verified)


def validate_game_root(path: Path) -> Path:
    root = path.resolve()
    if not (root / "Mirage7.exe").exists():
        raise SystemExit(f"Mirage7.exe를 찾을 수 없습니다: {root}")
    if not (root / "Mirage7_Data").exists():
        raise SystemExit(f"Mirage7_Data 폴더를 찾을 수 없습니다: {root}")
    return root


def detect_game_root(raw: str | None) -> Path:
    if raw:
        return validate_game_root(Path(raw.strip('"')))

    candidates = [
        Path.cwd(),
        Path(r"C:\Games\Mirage 7"),
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\Mirage 7"),
        Path(r"C:\Program Files\Steam\steamapps\common\Mirage 7"),
    ]
    for candidate in candidates:
        if (candidate / "Mirage7.exe").exists() and (candidate / "Mirage7_Data").exists():
            return candidate.resolve()

    print("Mirage 7 설치 폴더를 찾지 못했습니다.")
    user_input = input(r"게임 폴더 경로를 입력하세요. 예: C:\Games\Mirage 7 > ").strip()
    return validate_game_root(Path(user_input.strip('"')))


def copy_tree_contents(src: Path, dst: Path, installed_files: list[str]) -> None:
    if not src.exists():
        return
    for item in sorted(src.rglob("*")):
        if item.is_dir():
            continue
        rel = item.relative_to(src)
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(item, target)
        installed_files.append(str(target))


def install_runtime(payload_dir: Path, game_root: Path) -> list[str]:
    installed: list[str] = []
    runtime_dir = payload_dir / "runtime"
    if runtime_dir.exists():
        for name in ("winhttp.dll", "doorstop_config.ini"):
            source = runtime_dir / name
            if source.exists():
                target = game_root / name
                shutil.copy2(source, target)
                installed.append(str(target))
        copy_tree_contents(runtime_dir / "BepInEx" / "core", game_root / "BepInEx" / "core", installed)

    plugin_dir = payload_dir / "plugins"
    copy_tree_contents(plugin_dir, game_root / "BepInEx" / "plugins", installed)

    runtime_replacer = game_root / "BepInEx" / "plugins" / "Mirage7RuntimeTextReplacer.dll"
    if runtime_replacer.exists():
        disabled = runtime_replacer.with_suffix(runtime_replacer.suffix + ".disabled")
        runtime_replacer.replace(disabled)
        installed.append(str(disabled))
    return installed


def patch_game_text(payload_dir: Path, game_root: Path) -> tuple[list[dict[str, object]], int]:
    replacements = load_korean_assets(payload_dir / "textassets")
    data_dir = game_root / "Mirage7_Data"
    bundle_dir = data_dir / "StreamingAssets" / "aa" / "StandaloneWindows"
    if not bundle_dir.exists():
        raise SystemExit(f"Addressables 번들 폴더를 찾을 수 없습니다: {bundle_dir}")

    backup_root = game_root / "_ko_patch_backup" / time.strftime("%Y%m%d-%H%M%S")
    changed: list[dict[str, object]] = []
    already_current = 0
    candidate_files = sorted(bundle_dir.glob("*.bundle")) + sorted(data_dir.glob("*.assets"))
    for unity_file in candidate_files:
        names = find_textasset_names(unity_file, replacements)
        if not names:
            continue
        missing_before = verify_unity_file(unity_file, replacements, set(names))
        if not missing_before:
            already_current += 1
            continue
        backup_path = backup_root / unity_file.relative_to(game_root)
        backup_path.parent.mkdir(parents=True, exist_ok=True)
        if not backup_path.exists():
            shutil.copy2(unity_file, backup_path)
        patched = patch_unity_file(unity_file, replacements)
        missing = verify_unity_file(unity_file, replacements, set(names))
        if missing:
            raise SystemExit(f"검증 실패: {unity_file.name}: {missing}")
        changed.append(
            {
                "file": str(unity_file),
                "backup": str(backup_path),
                "assets": sorted(names),
                "patched": sorted(patched),
            }
        )

    if not changed and not already_current:
        raise SystemExit("패치할 영어 TextAsset을 찾지 못했습니다. 게임 버전이 다를 수 있습니다.")

    if changed:
        backup_root.mkdir(parents=True, exist_ok=True)
        (backup_root / "patch_manifest.json").write_text(
            json.dumps(changed, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    return changed, already_current


def write_patch_marker(game_root: Path, changed: list[dict[str, object]], installed_files: list[str]) -> None:
    marker = {
        "patch": "Mirage 7 Korean Patch",
        "version": PATCH_VERSION,
        "installed_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "changed_files": changed,
        "installed_files": installed_files,
    }
    (game_root / PATCH_MARKER).write_text(json.dumps(marker, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def restore_latest_backup(game_root: Path) -> None:
    backup_parent = game_root / "_ko_patch_backup"
    if not backup_parent.exists():
        raise SystemExit("복원할 백업 폴더가 없습니다.")
    backups = sorted([p for p in backup_parent.iterdir() if p.is_dir()], reverse=True)
    if not backups:
        raise SystemExit("복원할 백업 폴더가 없습니다.")
    latest = backups[0]
    manifest_path = latest / "patch_manifest.json"
    if not manifest_path.exists():
        raise SystemExit(f"백업 매니페스트가 없습니다: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for row in manifest:
        source = Path(row["backup"])
        target = Path(row["file"])
        if source.exists():
            shutil.copy2(source, target)

    marker_path = game_root / PATCH_MARKER
    if marker_path.exists():
        try:
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
            for file_name in marker.get("installed_files", []):
                path = Path(file_name)
                if path.name.startswith("Mirage7") and path.exists():
                    path.unlink()
        except Exception:
            pass
        marker_path.unlink(missing_ok=True)
    print(f"복원 완료: {latest}")


def install(args: argparse.Namespace) -> None:
    payload_dir = find_payload_dir()
    game_root = detect_game_root(args.game_root)
    print(f"대상 게임 폴더: {game_root}")
    installed_files = install_runtime(payload_dir, game_root)
    changed, already_current = patch_game_text(payload_dir, game_root)
    marker_path = game_root / PATCH_MARKER
    if changed or not marker_path.exists():
        write_patch_marker(game_root, changed, installed_files)
    if changed:
        print(f"한국어 패치 적용 완료. 변경 파일: {len(changed)}개")
    else:
        print(f"이미 최신 한국어 패치가 적용되어 있습니다. 확인 파일: {already_current}개")
    print("게임을 완전히 종료한 뒤 다시 실행해주세요.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Mirage 7 Korean Patch Installer")
    parser.add_argument("game_root_positional", nargs="?", help="Mirage 7 설치 폴더")
    parser.add_argument("--game-root", help="Mirage 7 설치 폴더")
    parser.add_argument("--restore", action="store_true", help="가장 최근 백업으로 복원")
    args = parser.parse_args()
    if not args.game_root and args.game_root_positional:
        args.game_root = args.game_root_positional
    return args


def main() -> int:
    configure_console()
    args = parse_args()
    game_root = detect_game_root(args.game_root) if args.restore else None
    if args.restore:
        restore_latest_backup(game_root)
    else:
        install(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
