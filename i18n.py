# -*- coding: utf-8 -*-
# =====================================================================
#  i18n.py   画面の言葉を言語ごとにまとめた辞書（日本語・英語）
#
#  画面に出る言葉は、すべてここから tr("名前") で取り出します。
#  新しい言語を足すときは、LANGUAGES と TEXTS に1組加えるだけです。
#  （i18n は internationalization の i と n の間に18文字あることからの略語）
#
#  選んだ言語は、プログラムと同じ場所の solfege_settings.json に覚えておきます。
# =====================================================================

import json
import locale
import os
import sys

LANGUAGES = {"ja": "日本語", "en": "English"}

TEXTS = {
    "ja": {
        "title": "Easy Solfege {version}",
        "hint": "左クリック：音を出す　右クリック：出題に使う／使わない（●の鍵盤が出題に使われる）",
        "play_prompt": "鍵盤を弾いてみてください",
        "range": "音域",
        "ranges": ["さらに低い", "低音", "中音", "高音", "さらに高い"],
        "sound": "音色",
        "practice": "練習",
        "next": "次の問題(N)",
        "repeat": "もう一度(R)",
        "count": "音数",
        "rest": "休符",
        "tempo": "テンポ",
        "tonic": "主音を鳴らす(C)",
        "tonic_first": "出題の前に主音",
        "check": "答え合わせ",
        "question": "問題(M)",
        "answer": "解答",
        "result": "合否",
        "input": "入力(I)　鍵盤を弾くと答えとして記録",
        "key": "調（選ぶとその音階を出題）",
        "score": "楽譜",
        "staff_q": "問題の楽譜",
        "staff_a": "解答の楽譜（正解は緑・まちがいは赤）",
        "hidden": "（表示しない）",
        "keep": "鳴らしておく",
        "stop": "止める",
        "key_info": "{name}　主音 {tonic}",
        "need_notes": "鍵盤を右クリックして、出題に使う音を選んでください。",
        "help_title": "Easy Solfege　ヘルプ",
        "help_missing": "ヘルプのファイルが見つかりませんでした。",
        "menu_run": "実行",
        "menu_next": "次の問題",
        "menu_repeat": "もう一度",
        "menu_keep": "鳴らしておく/止める",
        "menu_quit": "終了",
        "menu_help": "ヘルプ",
        "menu_usage": "使い方",
        "menu_about": "このソフトは？",
        "menu_lang": "言語 / Language",
        "about_title": "このソフトは？",
        "about": ("Easy Solfege　Python版 {version}\n\n"
                  "原作：Solfege（2002年、Delphi版）　作者 Y. Katayama\n"
                  "Python版・ブラウザー版：2026年　Y. Katayama\n"
                  "ブラウザー版（視唱練習つき）：https://oberon-loves-music.github.io/Solfege/\n"
                  "作成にあたり Anthropic の AI「Claude」の支援を受けました。\n\n"
                  "MIT License　Copyright (c) 2002, 2026 Y. Katayama"),
        "help_file": "solfegehelp.txt",
        # 音名（ド＝0 … シ＝6）と、調の名前（KEYS と同じ順番）
        "letters": ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"],
        "key_names": ["ハ長調　C-dur", "変ニ長調　Des-dur", "ニ長調　D-dur", "変ホ長調　Es-dur",
                      "ホ長調　E-dur", "ヘ長調　F-dur", "嬰ヘ長調　Fis-dur", "ト長調　G-dur",
                      "変イ長調　As-dur", "イ長調　A-dur", "変ロ長調　B-dur", "ロ長調　H-dur",
                      "ハ短調　c-moll", "嬰ハ短調　cis-moll", "ニ短調　d-moll", "変ホ短調　es-moll",
                      "ホ短調　e-moll", "ヘ短調　f-moll", "嬰ヘ短調　fis-moll", "ト短調　g-moll",
                      "嬰ト短調　gis-moll", "イ短調　a-moll", "変ロ短調　b-moll", "ロ短調　h-moll"],
    },
    "en": {
        "title": "Easy Solfege {version}",
        "hint": "Left-click: play   Right-click: use / don't use in questions (keys with ● are used)",
        "play_prompt": "Try playing the keyboard",
        "range": "Range",
        "ranges": ["Lowest", "Low", "Middle", "High", "Highest"],
        "sound": "Sound",
        "practice": "Practice",
        "next": "Next (N)",
        "repeat": "Repeat (R)",
        "count": "Notes",
        "rest": "Rests",
        "tempo": "Tempo",
        "tonic": "Tonic (C)",
        "tonic_first": "Tonic first",
        "check": "Check",
        "question": "Question (M)",
        "answer": "Answer",
        "result": "Result",
        "input": "Input (I)  record the keys you play as answers",
        "key": "Key (selects its scale)",
        "score": "Score",
        "staff_q": "Question",
        "staff_a": "Answer (green = right, red = wrong)",
        "hidden": "(hidden)",
        "keep": "Keep playing",
        "stop": "Stop",
        "key_info": "{name}   tonic {tonic}",
        "need_notes": "Right-click the keyboard to choose the notes used in questions.",
        "help_title": "Easy Solfege Help",
        "help_missing": "The help file was not found.",
        "menu_run": "Practice",
        "menu_next": "Next question",
        "menu_repeat": "Repeat",
        "menu_keep": "Keep playing / Stop",
        "menu_quit": "Quit",
        "menu_help": "Help",
        "menu_usage": "How to use",
        "menu_about": "About",
        "menu_lang": "Language / 言語",
        "about_title": "About Easy Solfege",
        "about": ("Easy Solfege  Python version {version}\n\n"
                  "Original: Solfege (2002, Delphi) by Y. Katayama\n"
                  "Python and browser versions: 2026, Y. Katayama\n"
                  "Browser version (with sight-singing): https://oberon-loves-music.github.io/Solfege/\n"
                  "Developed with the assistance of Anthropic's AI, Claude.\n\n"
                  "MIT License  Copyright (c) 2002, 2026 Y. Katayama"),
        "help_file": "solfegehelp_en.txt",
        "letters": ["C", "D", "E", "F", "G", "A", "B"],
        "key_names": ["C major", "D♭ major", "D major", "E♭ major", "E major", "F major",
                      "F♯ major", "G major", "A♭ major", "A major", "B♭ major", "B major",
                      "C minor", "C♯ minor", "D minor", "E♭ minor", "E minor", "F minor",
                      "F♯ minor", "G minor", "G♯ minor", "A minor", "B♭ minor", "B minor"],
    },
}

_current = "ja"


def _settings_path():
    """設定ファイルの場所：exe ならその exe の隣、そうでなければこのファイルの隣"""
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "solfege_settings.json")


def load():
    """前回選んだ言語を読み込む。初めてのときは、Windows の言語設定が日本語なら日本語、ほかは英語"""
    global _current
    try:
        with open(_settings_path(), encoding="utf-8") as f:
            code = json.load(f).get("language")
        if code in TEXTS:
            _current = code
            return
    except (OSError, ValueError):
        pass
    try:
        loc = locale.getlocale()[0] or ""
    except Exception:
        loc = ""
    _current = "ja" if loc.lower().startswith(("ja", "japanese")) else "en"


def set_language(code):
    """言語を切り替えて、設定ファイルに書いておく（書けない場所なら覚えるのはあきらめる）"""
    global _current
    if code in TEXTS:
        _current = code
        try:
            with open(_settings_path(), "w", encoding="utf-8") as f:
                json.dump({"language": code}, f)
        except OSError:
            pass


def current():
    return _current


def tr(name, **values):
    """いまの言語の言葉を取り出す。{version} のような差し込み部分があれば埋める"""
    text = TEXTS[_current][name]
    return text.format(**values) if values and isinstance(text, str) else text
