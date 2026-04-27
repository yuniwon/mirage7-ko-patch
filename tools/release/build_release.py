#!/usr/bin/env python3
"""Build a distributable Mirage 7 Korean patch ZIP."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


VERSION = "0.1.0-playtest.2"
PACKAGE_NAME = f"Mirage7KoreanPatch-v{VERSION}"
PLUGIN_NAMES = [
    "Mirage7AddressablesCrcBypass.dll",
    "Mirage7KoreanFontFallback.dll",
]


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def existing_source(path: Path) -> Path:
    if path.exists():
        return path
    manual_restore_backup = Path(str(path) + ".manualrestorebak")
    if manual_restore_backup.exists():
        return manual_restore_backup
    raise SystemExit(f"Missing required file: {path}")


def copy_file(src: Path, dst: Path) -> None:
    source = existing_source(src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, dst)


def copy_tree(src: Path, dst: Path) -> None:
    if not src.exists():
        raise SystemExit(f"Missing required directory: {src}")
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def run_pyinstaller(root: Path) -> Path:
    subprocess.run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            "--onedir",
            "--name",
            "Mirage7KoreanPatch",
            "--exclude-module",
            "pandas",
            "--exclude-module",
            "pyarrow",
            "--exclude-module",
            "sqlalchemy",
            "--exclude-module",
            "matplotlib",
            "--exclude-module",
            "scipy",
            "--exclude-module",
            "IPython",
            "--exclude-module",
            "notebook",
            "--collect-data",
            "UnityPy",
            str(root / "tools" / "release" / "mirage7_ko_patcher.py"),
        ],
        cwd=root,
        check=True,
    )
    build_dir = root / "dist" / "Mirage7KoreanPatch"
    if not (build_dir / "Mirage7KoreanPatch.exe").exists():
        raise SystemExit("PyInstaller output was not created.")
    return build_dir


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\n", "\r\n"), encoding="utf-8")


def build_payload(root: Path, game_root: Path, package_dir: Path) -> None:
    payload = package_dir / "payload"
    copy_tree(root / "working" / "ko" / "textassets", payload / "textassets")

    runtime = payload / "runtime"
    copy_file(game_root / "winhttp.dll", runtime / "winhttp.dll")
    copy_file(game_root / "doorstop_config.ini", runtime / "doorstop_config.ini")
    copy_tree(game_root / "BepInEx" / "core", runtime / "BepInEx" / "core")

    plugin_dir = payload / "plugins"
    for name in PLUGIN_NAMES:
        copy_file(game_root / "BepInEx" / "plugins" / name, plugin_dir / name)


def write_docs(package_dir: Path) -> None:
    write_text(
        package_dir / "README_KO.txt",
        f"""Mirage 7 한국어 패치 v{VERSION}

설치 방법
1. ZIP 압축을 아무 폴더에 풉니다.
2. Mirage7KoreanPatch.exe를 실행합니다.
3. 게임 폴더가 자동으로 잡히지 않으면 [찾아보기]로 Mirage 7 설치 폴더를 선택합니다.
   예: C:\\Games\\Mirage 7
4. [한국어 패치 설치]를 누릅니다.
5. 게임을 완전히 종료한 뒤 다시 실행합니다.

복원 방법
- Mirage7KoreanPatch.exe를 실행한 뒤 [원본 복원]을 누릅니다.
- 복원은 이 설치기가 패치할 때 남긴 원본 백업으로만 동작합니다.
- 원본으로 완전히 되돌아가지 않으면 Steam에서 파일 무결성 검사를 실행하세요.

주의
- 이 배포본은 원본 게임 파일을 포함하지 않습니다.
- 설치 시 사용자의 로컬 Mirage 7 파일을 백업한 뒤 TextAsset만 패치합니다.
- 한글 표시를 위해 BepInEx 런타임과 한국어 폰트 플러그인을 함께 설치합니다.
- Lore 탭에 같은 항목이 반복 표시되는 문제는 현재 원본 UI 갱신 버그로 기록되어 있습니다.
- 명령줄에 익숙한 사용자는 `Mirage7KoreanPatch.exe "게임 폴더"` 또는 `Mirage7KoreanPatch.exe --restore "게임 폴더"` 형식도 사용할 수 있습니다.
""",
    )
    write_text(package_dir / "VERSION.txt", VERSION + "\n")
    write_text(
        package_dir / "THIRD_PARTY_NOTICES.txt",
        """Third-party components

BepInEx
- Project: https://github.com/BepInEx/BepInEx
- License: LGPL-2.1
- Included files: winhttp.dll, doorstop_config.ini, BepInEx/core/*

UnityPy
- Bundled inside Mirage7KoreanPatch.exe by PyInstaller as part of the patch installer.

This package does not include original Mirage 7 game assets.
""",
    )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest(package_dir: Path, zip_path: Path | None = None) -> None:
    files = []
    for path in sorted(p for p in package_dir.rglob("*") if p.is_file()):
        files.append(
            {
                "path": path.relative_to(package_dir).as_posix(),
                "size": path.stat().st_size,
                "sha256": sha256(path),
            }
        )
    manifest = {
        "name": PACKAGE_NAME,
        "version": VERSION,
        "file_count": len(files),
        "files": files,
    }
    if zip_path:
        manifest["zip_sha256"] = sha256(zip_path)
        manifest["zip_size"] = zip_path.stat().st_size
    (package_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def make_zip(root: Path, package_dir: Path) -> Path:
    release_dir = root / "release"
    release_dir.mkdir(parents=True, exist_ok=True)
    zip_path = release_dir / f"{PACKAGE_NAME}.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(p for p in package_dir.rglob("*") if p.is_file()):
            archive.write(path, Path(PACKAGE_NAME) / path.relative_to(package_dir))
    return zip_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-root", default=r"C:\Games\Mirage 7")
    args = parser.parse_args()

    root = repo_root()
    game_root = Path(args.game_root).resolve()
    if not (game_root / "Mirage7.exe").exists():
        raise SystemExit(f"Mirage 7 game root not found: {game_root}")

    pyinstaller_dir = run_pyinstaller(root)
    package_dir = root / "dist" / PACKAGE_NAME
    if package_dir.exists():
        shutil.rmtree(package_dir)
    shutil.copytree(pyinstaller_dir, package_dir)
    build_payload(root, game_root, package_dir)
    write_docs(package_dir)
    write_manifest(package_dir)
    zip_path = make_zip(root, package_dir)
    write_manifest(package_dir, zip_path)
    print(json.dumps({"package_dir": str(package_dir), "zip": str(zip_path), "sha256": sha256(zip_path)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
