#!/usr/bin/env python3
"""Create a Korean segment TSV from extracted English Mirage 7 segments.

This script produces a complete draft table. It uses curated translations for
high-risk UI and lore terms, and can optionally call deep-translator for rows
that do not have a curated translation yet.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import time
from pathlib import Path


TAG_RE = re.compile(r"<[^>]+>")


CURATED_BY_SOURCE = {
    "": "",
    " ": " ",
    "New Game": "새 게임",
    "Credits": "크레딧",
    "Resume": "계속하기",
    "Options": "설정",
    "Load": "불러오기",
    "Change User": "사용자 변경",
    "Any unsaved progress will be lost!": "저장하지 않은 진행 상황이 사라집니다!",
    "Pre-existing data will be overwritten!": "기존 데이터가 덮어쓰기됩니다!",
    "Main Menu": "메인 메뉴",
    "Quit": "종료",
    "Empty Slot": "빈 슬롯",
    "Select Save Slot": "저장 슬롯 선택",
    "Hold to confirm": "길게 눌러 확인",
    "Back": "뒤로",
    "Game": "게임",
    "Controls": "조작",
    "Audio": "오디오",
    "Graphics": "그래픽",
    "Customize": "사용자 설정",
    "Combat Difficulty": "전투 난이도",
    "Puzzle Hints": "퍼즐 힌트",
    "Story": "스토리",
    "Normal": "보통",
    "Challenge": "도전",
    "On": "켜기",
    "Off": "끄기",
    "Aim Lock": "조준 고정",
    "Subtitles": "자막",
    "Tutorials": "튜토리얼",
    "Vibration": "진동",
    "Language": "언어",
    "English": "영어",
    "Italiano": "이탈리아어",
    "Français": "프랑스어",
    "Español": "스페인어",
    "Deutsch": "독일어",
    "简体中文": "중국어 간체",
    "繁体中文": "중국어 번체",
    "日本語": "일본어",
    "Aim Sensitivity": "조준 감도",
    "Invert Aim X": "조준 X축 반전",
    "Invert Aim Y": "조준 Y축 반전",
    "Resolution": "해상도",
    "Full Screen": "전체 화면",
    "Full Screen Window": "전체 화면 창",
    "Maximized Window": "최대화 창",
    "Windowed": "창 모드",
    "V-Sync": "수직 동기화",
    "Resolution Scale": "해상도 배율",
    "Details": "디테일",
    "Low": "낮음",
    "Medium": "중간",
    "High": "높음",
    "Very High": "매우 높음",
    "Anti Aliasing": "안티앨리어싱",
    "Lights": "조명",
    "Shadows": "그림자",
    "Bloom": "블룸",
    "Depth Of Field": "피사계 심도",
    "Ambient Occlusion": "앰비언트 오클루전",
    "Volumetrics": "볼류메트릭",
    "Motion Blur": "모션 블러",
    "Main Volume": "전체 음량",
    "Music": "음악",
    "Sound Effects": "효과음",
    "Voices": "음성",
    "UI": "UI",
    "Interact": "상호작용",
    "Jump / Climb": "점프 / 오르기",
    "Customize Controls": "조작 설정",
    "Forward": "앞으로",
    "Backward": "뒤로",
    "Left": "왼쪽",
    "Right": "오른쪽",
    "Sprint": "달리기",
    "Lizard Eye": "도마뱀 눈",
    "Dodging": "회피",
    "Melee": "근접 공격",
    "Drink": "마시기",
    "Inventory": "소지품",
    "Ranged Aim": "원거리 조준",
    "Ranged Shoot": "원거리 발사",
    "Projectile Type": "투사체 종류",
    "Torch": "횃불",
    "Reset keys": "키 초기화",
    "All keys must be defined!": "모든 키를 지정해야 합니다!",
    "All buttons must be defined!": "모든 버튼을 지정해야 합니다!",
    "Press any button": "아무 버튼이나 누르세요",
    "controller disconnected": "컨트롤러 연결 끊김",
    "Please reconnect your controller to continue": "계속하려면 컨트롤러를 다시 연결하세요",
    "Clues": "단서",
    "Close": "닫기",
    "Rotate": "회전",
    "Change Item": "아이템 변경",
    "Use": "사용",
    "Skip": "건너뛰기",
    "hold": "길게 누르기",
    "Sprint": "달리기",
    "Climb": "오르기",
    "Jump": "점프",
    "Examine": "살펴보기",
    "Pick up": "줍기",
    "Lizard eye": "도마뱀 눈",
    "Roll": "구르기",
    "Slide": "미끄러지기",
    "Dagger": "단검",
    "Sheathe": "집어넣기",
    "Torch Off": "횃불 끄기",
    "Torch On": "횃불 켜기",
    "Aim": "조준",
    "Shoot": "발사",
    "Exit": "나가기",
    "Desert": "사막",
    "Small oasis": "작은 오아시스",
    "That night...": "그날 밤...",
    "Caves": "동굴",
    "Temple Entrance": "사원 입구",
    "Temple of Aranya": "아란야 사원",
    "Oasis of Jala": "잘라의 오아시스",
    "Palace of the Moon": "달의 궁전",
    "Some hours later...": "몇 시간 뒤...",
    "The morning after...": "다음 날 아침...",
    "The whispering darkness": "속삭이는 어둠",
    "Many hours later...": "오랜 시간이 흐른 뒤...",
    "Canteen": "수통",
    "Waterleaf": "물잎풀",
    "Water": "물",
    "Celestial Chanter": "천상의 찬터",
    "Sandigger tendon": "샌디거 힘줄",
    "Forked branch": "갈라진 나뭇가지",
    "Sling handle": "새총 손잡이",
    "Slingshot": "새총",
    "Flint stone": "부싯돌",
    "Flint and steel": "부싯돌과 부시",
    "Dates": "대추야자",
    "Stones": "돌멩이",
    "Medallion": "메달",
    "Wooden stick": "나무 막대",
    "Rags": "누더기",
    "Decorated flask": "장식된 병",
    "Dry wood": "마른 장작",
    "Human rib": "사람 갈비뼈",
    "Grappling hook": "갈고리",
    "Rope": "밧줄",
    "Human remains": "인간의 유해",
    "An old scroll": "낡은 두루마리",
    "An ancient tablet": "고대 석판",
    "Statue": "조각상",
    "Statue of Aranya": "아란야 조각상",
    "Wood shard": "나무 파편",
    "Coconut": "코코넛",
    "Clay": "점토",
    "Bowl": "그릇",
    "Pair of pliers": "펜치",
    "Bones": "뼈",
    "Lotus seeds": "연꽃 씨앗",
    "Sand pouch": "모래 주머니",
    "Obsidian sphere": "흑요석 구슬",
    "Terracotta flask": "테라코타 병",
    "Terracotta bomb": "테라코타 폭탄",
    "Broken gong": "부서진 징",
    "Gong": "징",
    "Oiled rags": "기름 먹인 누더기",
    "Powder bag": "화약 주머니",
    "Key": "열쇠",
    "Wooden bucket": "나무 양동이",
    "Metal ring": "금속 고리",
    "Flag": "깃발",
    "Crowned skull": "왕관 쓴 해골",
    "Asim's brooch": "아심의 브로치",
    "Phoenix egg": "불사조 알",
    "Phoenix statue": "불사조 조각상",
    "Lotus seed paste": "연꽃 씨앗 반죽",
    "Oil flask": "기름병",
    "Bird egg": "새알",
    "Moon Cake dough": "월병 반죽",
    "Moon Cake": "월병",
    "Chopped dates": "잘게 썬 대추야자",
    "Teapot": "찻주전자",
    "Venom gland": "독샘",
    "Tiny bell": "작은 방울",
    "Feather": "깃털",
    "Wind chimes": "풍경",
    "Dates tea": "대추야자차",
    "Sanctuary key": "성소 열쇠",
    "Emerald key": "에메랄드 열쇠",
    "Sapphire key": "사파이어 열쇠",
    "Ruby key": "루비 열쇠",
    "Opal key": "오팔 열쇠",
    "Platter": "접시",
    "Kohl": "콜",
    "Small brush": "작은 붓",
    "Tissue": "천",
    "Piece of red cloth": "붉은 천 조각",
    "Reflective gem": "반사되는 보석",
    "Shield": "방패",
    "Small doll": "작은 인형",
    "Doll": "인형",
    "Dressed small doll": "옷 입힌 작은 인형",
    "Dressed doll": "옷 입힌 인형",
    "Two wooden dolls": "나무 인형 두 개",
    "Mine and Rasha's dolls": "나와 라샤의 인형",
    "Silver key": "은 열쇠",
}


REPLACEMENTS = [
    ("Princess Taishma", "타이슈마 공주"),
    ("Lost Princess", "잃어버린 공주"),
    ("Project Mirage", "프로젝트 미라지"),
    ("Desert of Jahenazir", "자헤나지르 사막"),
    ("Desert Storm", "사막 폭풍"),
    ("Temple of Aranya", "아란야 사원"),
    ("Oasis of Jala", "잘라의 오아시스"),
    ("Palace of the Moon", "달의 궁전"),
    ("Moon Palace", "달의 궁전"),
    ("Treasury of Unfulfilled Wishes", "이루어지지 않은 소원의 보물고"),
    ("Witch of Jala", "잘라의 마녀"),
    ("Celestial Chanter", "천상의 찬터"),
    ("Moon Cake", "월병"),
    ("Waterleaves", "물잎풀"),
    ("Waterleaf", "물잎풀"),
    ("Sandigger", "샌디거"),
    ("Scolopendra", "스콜로펜드라"),
    ("Nadira", "나디라"),
    ("Rasha", "라샤"),
    ("Taishma", "타이슈마"),
    ("Aranya", "아란야"),
    ("Asim", "아심"),
    ("Jiji", "지지"),
    ("Vizier", "재상"),
    ("Foster", "포스터"),
    ("Friedrich", "프리드리히"),
    ("Hassan", "하산"),
    ("Morales", "모랄레스"),
    ("Nakano", "나카노"),
    ("Dudko", "두드코"),
    ("Hartgrave", "하트그레이브"),
    ("Frank", "프랭크"),
]


CURATED_BY_KEY = {
    "Menu_ENG#0001.Language_Warning": "언어를 변경하면 게임이 메인 메뉴에서 다시 시작됩니다.\n\n저장하지 않은 진행 상황은 사라집니다.",
    "Desert Objectives_ENG#0001.Fill_Canteen2": "수통을 채우려면 물잎풀을 <style=Important>%</style>개 더 모으세요",
    "Tutorials_ENG#0001.Detective_Desc": "지지의 도마뱀 눈으로 주변의 <style=Important>물 근원</style>을 감지하세요.",
    "Tutorials_ENG#0001.Detective_Desc_Obj": "지지의 도마뱀 눈으로 주변의 <style=Important>아이템</style>을 찾으세요.",
    "Tutorials_ENG#0001.Detective_Desc_Danger": "지지의 도마뱀 눈으로 주변의 <style=Important>위험</style>을 찾으세요.",
    "Tutorials_ENG#0001.SpiderBomb_Desc": "폭발하는 고치를 피하거나 <style=Important>구르기</style>로 빠져나오세요.",
    "Tutorials_ENG#0001.Burning_Desc": "땅에서 <style=Important>구르기</style>를 해 불을 끄세요.",
    "Tutorials_ENG#0001.Switch_Bullet_Desc": "<style=Important>조준 중</style> 투사체 종류를 바꾸세요.",
    "Tutorials_ENG#0001.Detective_Desc_Notes": "지지의 도마뱀 눈으로 주변의 <style=Important>음악 조각</style>을 찾으세요.",
    "Tutorials_ENG#0001.Ghost_Desc": "원령이 취약해졌을 때는 <style=Important>일반 무기</style>로 피해를 줄 수 있습니다.",
}


def protect_tokens(text: str) -> tuple[str, dict[str, str]]:
    tokens: dict[str, str] = {}

    def repl(match: re.Match[str]) -> str:
        key = f"__TAG{len(tokens)}__"
        tokens[key] = match.group(0)
        return key

    protected = TAG_RE.sub(repl, text)
    protected = protected.replace("%", "__PERCENT__")
    tokens["__PERCENT__"] = "%"
    return protected, tokens


def restore_tokens(text: str, tokens: dict[str, str]) -> str:
    for key, value in tokens.items():
        text = text.replace(key, value)
    return html.unescape(text)


def apply_glossary(text: str) -> str:
    result = text
    for source, target in REPLACEMENTS:
        result = result.replace(source, target)
    return result


def machine_translate(text: str, translator: object | None) -> str:
    if not text.strip() or translator is None:
        return ""
    protected, tokens = protect_tokens(text)
    try:
        translated = translator.translate(protected)
    except Exception:
        return ""
    return apply_glossary(restore_tokens(translated, tokens))


def curated_translate(row: dict[str, str]) -> str:
    sid = row["stable_id"]
    source = row["source_text"]
    if sid in CURATED_BY_KEY:
        return CURATED_BY_KEY[sid]
    if source in CURATED_BY_SOURCE:
        return CURATED_BY_SOURCE[source]
    return ""


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "stable_id",
        "asset",
        "record_index",
        "field_key",
        "source_text",
        "ko_text",
        "comment",
        "translation_status",
    ]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="C:/Games/Mirage 7/working/source_text/english_segments.tsv")
    parser.add_argument("--out", default="working/ko/ko_segments.tsv")
    parser.add_argument("--machine", action="store_true", help="Use deep-translator for non-curated rows")
    parser.add_argument("--sleep", type=float, default=0.08, help="Delay between machine translation calls")
    parser.add_argument("--cache", default="working/ko/translation_cache.json", help="Machine translation cache")
    parser.add_argument("--max-calls", type=int, default=0, help="Maximum machine translation calls for this run")
    args = parser.parse_args()

    translator = None
    if args.machine:
        from deep_translator import GoogleTranslator

        translator = GoogleTranslator(source="en", target="ko")

    cache_path = Path(args.cache)
    if cache_path.exists():
        cache: dict[str, str] = json.loads(cache_path.read_text(encoding="utf-8"))
    else:
        cache = {}

    source_rows = read_rows(Path(args.source))
    output_rows: list[dict[str, str]] = []
    calls = 0
    for index, row in enumerate(source_rows, start=1):
        ko = curated_translate(row)
        status = "curated" if ko or not row["source_text"].strip() else "blank"
        if not ko and row["source_text"].strip():
            cached = cache.get(row["source_text"])
            if cached:
                ko = cached
                status = "machine_draft"
            elif translator is not None and (args.max_calls <= 0 or calls < args.max_calls):
                ko = machine_translate(row["source_text"], translator)
                if ko:
                    cache[row["source_text"]] = ko
                calls += 1
                status = "machine_draft" if ko else "untranslated"
                time.sleep(args.sleep)
            else:
                status = "untranslated"
        output_rows.append(
            {
                "stable_id": row["stable_id"],
                "asset": row["asset"],
                "record_index": row["record_index"],
                "field_key": row["field_key"],
                "source_text": row["source_text"],
                "ko_text": ko,
                "comment": row.get("comment", ""),
                "translation_status": status,
            }
        )
        if index % 25 == 0:
            write_rows(Path(args.out), output_rows + [
                {
                    "stable_id": r["stable_id"],
                    "asset": r["asset"],
                    "record_index": r["record_index"],
                    "field_key": r["field_key"],
                    "source_text": r["source_text"],
                    "ko_text": "",
                    "comment": r.get("comment", ""),
                    "translation_status": "pending",
                }
                for r in source_rows[index:]
            ])
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    write_rows(Path(args.out), output_rows)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    counts: dict[str, int] = {}
    for row in output_rows:
        counts[row["translation_status"]] = counts.get(row["translation_status"], 0) + 1
    print(counts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
