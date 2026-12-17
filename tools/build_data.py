#!/usr/bin/env python3
"""Build data/game.json for the PWA from the PyQt6 edition.

Reuses kana_typing_py/data.py line_units so the input variants are
exactly the desktop ones (romaji variants, JIS kana sequences, pinyin
+ tone digit, zhuyin keystrokes, Korean dubeolsik, Russian JCUKEN
with ё on the е key).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY_DIR = ROOT.parent / "kana_typing_py"
sys.path.insert(0, str(PY_DIR))

import core  # noqa: E402
import data as game_data  # noqa: E402

POS_KEY = {
    "ja_romaji": "ja", "ja_kana": "ja", "en": "en",
    "zh_pinyin": "zh", "zh_zhuyin": "zh", "ko": "ko", "ru": "ru",
}


def reading_pairs(entry, mode, units):
    """Static [main, sub] guide pairs, or a transcription string.

    ja_romaji sub is computed in JS from the chosen variant (like the
    desktop GUI), so only the main kana is stored there.
    """
    if mode == "ja_romaji":
        return [[u.text, ""] for u in units]
    if mode == "ja_kana":
        return [[u.text, ""] for u in units]
    if mode == "zh_pinyin":
        tone_chars = entry["zh"].get("pinyin_tone_chars") or []
        pairs = []
        for i, unit in enumerate(units):
            spelling = unit.variants[0] if unit.variants else ""
            display = tone_chars[i] if i < len(tone_chars) and tone_chars[i] else spelling
            if spelling and spelling[-1].isdigit():
                display = display + spelling[-1]
            if spelling == " ":
                display = "␣"
            pairs.append([unit.text, display])
        return pairs
    if mode == "zh_zhuyin":
        readings = entry["zh_tw"].get("zhuyin") or []
        pairs = []
        for i, unit in enumerate(units):
            sub = readings[i] if i < len(readings) else ""
            if sub in ("…", "〇", "○"):
                sub = "␣"
            pairs.append([unit.text, sub])
        return pairs
    if mode == "ko":
        return entry.get("ko_kana", "")
    if mode == "ru":
        return entry.get("ru_latin", "")
    return None  # en: no reading row


def main():
    gd = game_data.load_game_data(PY_DIR)
    assert len(gd.phrases) == 581, len(gd.phrases)
    phrases = []
    for entry in gd.phrases:
        modes = {}
        for mode in game_data.MODE_IDS:
            units = game_data.line_units(entry, mode)
            sentence = game_data.line_sentence(entry, mode)
            pos = ""
            idx = entry.get("id")
            if isinstance(idx, int) and 0 <= idx < len(gd.pos_colors):
                codes = gd.pos_colors[idx].get(POS_KEY[mode], "")
                if isinstance(codes, str) and len(codes) == len(sentence):
                    pos = codes
            modes[mode] = {
                "s": sentence,
                "t": game_data.line_translation(entry, mode),
                "pos": pos,
                "u": [[u.text, list(u.variants)] for u in units],
                "r": reading_pairs(entry, mode, units),
            }
        phrases.append({"id": entry.get("id"), "modes": modes})

    layout = [
        [{"code": spec.code, "normal": spec.normal,
          "shifted": spec.shifted, "wide": spec.wide} for spec in row]
        for row in core.JIS_LAYOUT
    ]
    out = {
        "meta": {
            "layout": layout,
            "kanaLabels": core.JIS_KANA_KEY_LABELS,
            "kanaShiftLabels": core.JIS_KANA_SHIFT_LABELS,
            "koreanLabels": {k: list(v) for k, v in core.KOREAN_KEY_LABELS.items()},
            "russianLabels": core.RUSSIAN_KEY_LABELS,
            "zhuyinLabels": core.ZHUYIN_KEY_LABELS,
        },
        "phrases": phrases,
    }
    dest = ROOT / "data" / "game.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")),
                    encoding="utf-8")
    print(f"wrote {dest} ({dest.stat().st_size} bytes, {len(phrases)} phrases)")


if __name__ == "__main__":
    main()
