#!/usr/bin/env python3
"""Mirage 7 Korean patch installer.

This installer patches local Unity TextAssets in the user's own Mirage 7
installation. It does not contain or distribute original game assets.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import time
from pathlib import Path

import UnityPy


PATCH_VERSION = "0.1.0-playtest.2"
PATCH_MARKER = "_mirage7_ko_patch_manifest.json"
STEAM_APP_ID = "2325180"
CUSTOM_PLUGIN_NAMES = {
    "Mirage7AddressablesCrcBypass.dll",
    "Mirage7KoreanFontFallback.dll",
    "Mirage7RuntimeTextReplacer.dll",
    "Mirage7RuntimeTextReplacer.dll.disabled",
    "Mirage7TextProbe.dll",
}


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


def parse_steam_value(text: str, key: str) -> str | None:
    match = re.search(rf'"{re.escape(key)}"\s+"([^"]+)"', text, flags=re.IGNORECASE)
    return match.group(1) if match else None


def steam_library_paths() -> list[Path]:
    steam_roots = [
        Path(r"C:\Program Files (x86)\Steam"),
        Path(r"C:\Program Files\Steam"),
    ]
    libraries: list[Path] = []
    for steam_root in steam_roots:
        if (steam_root / "steamapps").exists():
            libraries.append(steam_root)
        libraryfolders = steam_root / "steamapps" / "libraryfolders.vdf"
        if not libraryfolders.exists():
            continue
        text = libraryfolders.read_text(encoding="utf-8", errors="ignore")
        for match in re.finditer(r'"path"\s+"([^"]+)"', text, flags=re.IGNORECASE):
            libraries.append(Path(match.group(1).replace("\\\\", "\\")))

    unique: list[Path] = []
    seen: set[str] = set()
    for path in libraries:
        resolved = str(path)
        if resolved.lower() not in seen:
            seen.add(resolved.lower())
            unique.append(path)
    return unique


def discover_game_roots() -> list[Path]:
    candidates = [
        Path.cwd(),
        Path(r"C:\Games\Mirage 7"),
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\Mirage 7"),
        Path(r"C:\Program Files\Steam\steamapps\common\Mirage 7"),
    ]
    for library in steam_library_paths():
        manifest = library / "steamapps" / f"appmanifest_{STEAM_APP_ID}.acf"
        if manifest.exists():
            text = manifest.read_text(encoding="utf-8", errors="ignore")
            installdir = parse_steam_value(text, "installdir") or "Mirage 7"
            candidates.append(library / "steamapps" / "common" / installdir)
        candidates.append(library / "steamapps" / "common" / "Mirage 7")

    roots: list[Path] = []
    seen: set[str] = set()
    for candidate in candidates:
        if (candidate / "Mirage7.exe").exists() and (candidate / "Mirage7_Data").exists():
            root = candidate.resolve()
            key = str(root).lower()
            if key not in seen:
                seen.add(key)
                roots.append(root)
    return roots


def detect_game_root(raw: str | None) -> Path:
    if raw:
        return validate_game_root(Path(raw.strip('"')))

    roots = discover_game_roots()
    if roots:
        return roots[0]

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
    marker_path = game_root / PATCH_MARKER
    if not marker_path.exists():
        raise SystemExit("한국어 패치 설치 기록이 없습니다. 복원 대신 Steam 파일 무결성 검사를 사용해주세요.")

    marker = json.loads(marker_path.read_text(encoding="utf-8"))
    changed_files = marker.get("changed_files") or []
    if not changed_files:
        print("복원할 원본 TextAsset 백업 기록이 없습니다.")
        print("현재 설치는 이미 패치된 파일 위에 런타임 파일만 다시 설치된 상태로 보입니다.")
        print("게임 원본으로 완전히 되돌리려면 Steam에서 파일 무결성 검사를 실행해주세요.")
        return

    for row in changed_files:
        source = Path(row["backup"])
        target = Path(row["file"])
        if source.exists():
            shutil.copy2(source, target)
        else:
            raise SystemExit(f"백업 파일이 없습니다: {source}")

    for file_name in marker.get("installed_files", []):
        path = Path(file_name)
        if not path.exists():
            continue
        if path.name in CUSTOM_PLUGIN_NAMES or path.name in {"winhttp.dll", "doorstop_config.ini"}:
            path.unlink()
    marker_path.unlink(missing_ok=True)
    print("복원 완료.")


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
    if len(sys.argv) == 1:
        return run_gui()
    args = parse_args()
    game_root = detect_game_root(args.game_root) if args.restore else None
    if args.restore:
        restore_latest_backup(game_root)
    else:
        install(args)
    return 0


def run_gui() -> int:
    import threading
    import traceback
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext

    root = tk.Tk()
    root.title(f"Mirage 7 한국어 패치 v{PATCH_VERSION}")
    root.geometry("700x500")
    root.minsize(620, 430)

    detected = discover_game_roots()
    path_var = tk.StringVar(value=str(detected[0]) if detected else "")
    status_var = tk.StringVar(
        value="Mirage 7 설치 폴더를 확인한 뒤 설치 또는 복원을 누르세요."
        if detected
        else "Mirage 7 설치 폴더를 찾지 못했습니다. 찾아보기로 게임 폴더를 선택하세요."
    )

    frame = tk.Frame(root, padx=18, pady=16)
    frame.pack(fill=tk.BOTH, expand=True)

    title = tk.Label(frame, text="Mirage 7 한국어 패치", font=("Malgun Gothic", 16, "bold"))
    title.pack(anchor="w")
    subtitle = tk.Label(
        frame,
        text="원본 게임 파일은 배포본에 포함하지 않으며, 설치 시 로컬 파일을 백업한 뒤 패치합니다.",
        font=("Malgun Gothic", 9),
        fg="#444444",
    )
    subtitle.pack(anchor="w", pady=(2, 14))

    path_row = tk.Frame(frame)
    path_row.pack(fill=tk.X)
    tk.Label(path_row, text="게임 폴더", font=("Malgun Gothic", 10)).pack(anchor="w")
    entry_row = tk.Frame(frame)
    entry_row.pack(fill=tk.X, pady=(4, 12))
    path_entry = tk.Entry(entry_row, textvariable=path_var, font=("Malgun Gothic", 10))
    path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def browse() -> None:
        selected = filedialog.askdirectory(title="Mirage 7 설치 폴더 선택")
        if selected:
            path_var.set(selected)

    tk.Button(entry_row, text="찾아보기", command=browse, width=10).pack(side=tk.LEFT, padx=(8, 0))

    button_row = tk.Frame(frame)
    button_row.pack(fill=tk.X, pady=(0, 10))

    log = scrolledtext.ScrolledText(frame, height=12, font=("Consolas", 9), wrap=tk.WORD)
    log.pack(fill=tk.BOTH, expand=True)
    log.insert(tk.END, "대기 중입니다.\n")
    log.configure(state=tk.DISABLED)

    def append(message: str) -> None:
        log.configure(state=tk.NORMAL)
        log.insert(tk.END, message.rstrip() + "\n")
        log.see(tk.END)
        log.configure(state=tk.DISABLED)

    def ui_call(func, *args) -> None:
        root.after(0, lambda: func(*args))

    def set_busy(busy: bool) -> None:
        install_button.configure(state=tk.DISABLED if busy else tk.NORMAL)
        restore_button.configure(state=tk.DISABLED if busy else tk.NORMAL)
        browse_button_state = tk.DISABLED if busy else tk.NORMAL
        for child in entry_row.winfo_children():
            if isinstance(child, tk.Button):
                child.configure(state=browse_button_state)

    def run_task(name: str, task) -> None:
        def worker() -> None:
            try:
                ui_call(set_busy, True)
                ui_call(status_var.set, f"{name} 진행 중...")
                ui_call(append, f"[{name}] 시작")
                task()
                ui_call(status_var.set, f"{name} 완료")
                ui_call(append, f"[{name}] 완료")
                ui_call(messagebox.showinfo, "완료", f"{name}이 완료되었습니다.\n게임을 완전히 종료한 뒤 다시 실행하세요.")
            except SystemExit as exc:
                text = str(exc) or "작업이 중단되었습니다."
                ui_call(status_var.set, "작업 실패")
                ui_call(append, "[오류] " + text)
                ui_call(messagebox.showerror, "오류", text)
            except Exception:
                detail = traceback.format_exc()
                ui_call(status_var.set, "작업 실패")
                ui_call(append, detail)
                ui_call(messagebox.showerror, "오류", "작업 중 오류가 발생했습니다. 아래 로그를 확인하세요.")
            finally:
                ui_call(set_busy, False)

        threading.Thread(target=worker, daemon=True).start()

    def selected_root(raw: str) -> Path:
        return validate_game_root(Path(raw.strip().strip('"')))

    def gui_install(raw_path: str) -> None:
        payload_dir = find_payload_dir()
        game_root = selected_root(raw_path)
        ui_call(append, f"대상 게임 폴더: {game_root}")
        installed_files = install_runtime(payload_dir, game_root)
        ui_call(append, f"런타임 설치 파일: {len(installed_files)}개")
        changed, already_current = patch_game_text(payload_dir, game_root)
        if changed or not (game_root / PATCH_MARKER).exists():
            write_patch_marker(game_root, changed, installed_files)
        if changed:
            ui_call(append, f"한국어 패치 적용 완료. 변경 파일: {len(changed)}개")
        else:
            ui_call(append, f"이미 최신 한국어 패치가 적용되어 있습니다. 확인 파일: {already_current}개")

    def gui_restore(raw_path: str) -> None:
        game_root = selected_root(raw_path)
        ui_call(append, f"대상 게임 폴더: {game_root}")
        restore_latest_backup(game_root)
        ui_call(append, "복원 기록 처리가 끝났습니다.")

    install_button = tk.Button(
        button_row,
        text="한국어 패치 설치",
        command=lambda: run_task("한국어 패치 설치", lambda: gui_install(path_var.get())),
        height=2,
        width=18,
    )
    install_button.pack(side=tk.LEFT)
    restore_button = tk.Button(
        button_row,
        text="원본 복원",
        command=lambda: run_task("원본 복원", lambda: gui_restore(path_var.get())),
        height=2,
        width=14,
    )
    restore_button.pack(side=tk.LEFT, padx=(8, 0))

    status = tk.Label(frame, textvariable=status_var, anchor="w", font=("Malgun Gothic", 9), fg="#333333")
    status.pack(fill=tk.X, pady=(10, 0))

    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
