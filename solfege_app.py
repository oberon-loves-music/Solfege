# -*- coding: utf-8 -*-
# =====================================================================
#  solfege_app.py   Easy Solfege Python版（本体）
#  出題・解答・合否・もう一度・鳴らしておく、の機能を加えて、元のソフトとほぼ同じ働きにする
#
#  ステップ2の画面（SolfegeWindow）を「継承」して、足りない部品と機能だけを書き足しています。
#  Delphi でいえば  type TForm2 = class(TForm1)  として機能を追加するのと同じ考え方です。
#  同じディレクトリーに midi_out.py と keyboard_window.py が必要です。
#
#  使い方（元の readme と同じ）
#    1. 鍵盤を右クリックして、出題に使う音を選ぶ（グレーの鍵盤は出題されない）
#    2. 右下の一覧で音色を選ぶ
#    3. 「鳴らしておく」で耳慣らし（「問題」に印を付けると音名が表示される）
#    4. 音数とテンポを決めて「次の問題」→ 聞こえた音を鍵盤で入力
#    5. 正解は ●、まちがいは × が付く。途中でも「もう一度」で聞き直せる
#    ※ 追加機能：「主音を鳴らす(C)」で基準の主音を聞ける。「出題の前に主音」に印を付けると、
#       毎回 主音 → 休み → 問題 の順に鳴る（相対音感で聞き取る練習用）
#       「調」の一覧で調を選ぶと、その音階の8つの鍵盤が出題用に選ばれ、主音もその調に変わる
# =====================================================================

import os
import sys
import random
import tkinter as tk
from tkinter import messagebox

from keyboard_window import SolfegeWindow, SOLFA, note_name
import i18n
from i18n import tr, LANGUAGES


# 24の調：（日本語名, ドイツ語名, 主音の音名番号 0=ド … 11=シ, 長調なら True）
KEYS = [
    ("ハ長調", "C-dur", 0, True), ("変ニ長調", "Des-dur", 1, True), ("ニ長調", "D-dur", 2, True),
    ("変ホ長調", "Es-dur", 3, True), ("ホ長調", "E-dur", 4, True), ("ヘ長調", "F-dur", 5, True),
    ("嬰ヘ長調", "Fis-dur", 6, True), ("ト長調", "G-dur", 7, True), ("変イ長調", "As-dur", 8, True),
    ("イ長調", "A-dur", 9, True), ("変ロ長調", "B-dur", 10, True), ("ロ長調", "H-dur", 11, True),
    ("ハ短調", "c-moll", 0, False), ("嬰ハ短調", "cis-moll", 1, False), ("ニ短調", "d-moll", 2, False),
    ("変ホ短調", "es-moll", 3, False), ("ホ短調", "e-moll", 4, False), ("ヘ短調", "f-moll", 5, False),
    ("嬰ヘ短調", "fis-moll", 6, False), ("ト短調", "g-moll", 7, False), ("嬰ト短調", "gis-moll", 8, False),
    ("イ短調", "a-moll", 9, False), ("変ロ短調", "b-moll", 10, False), ("ロ短調", "h-moll", 11, False),
]
# 調号に♭が付く調（主音の音名番号）。これらの調を選ぶと、楽譜の臨時記号を♭で書く
FLAT_MAJOR = {1, 3, 5, 8, 10}            # 変ニ・変ホ・ヘ・変イ・変ロ長調
FLAT_MINOR = {0, 2, 3, 5, 7, 10}         # ハ・ニ・変ホ・ヘ・ト・変ロ短調

# 音名番号 → （五線上の位置 0=ド～6=シ, 臨時記号）
SHARP_SPELL = [(0, ""), (0, "♯"), (1, ""), (1, "♯"), (2, ""), (3, ""), (3, "♯"),
               (4, ""), (4, "♯"), (5, ""), (5, "♯"), (6, "")]
FLAT_SPELL = [(0, ""), (1, "♭"), (1, ""), (2, "♭"), (2, ""), (3, ""), (4, "♭"),
              (4, ""), (5, "♭"), (5, ""), (6, "♭"), (6, "")]

# 五線譜の寸法
STAFF_W, STAFF_H = 318, 150             # 左右2つの五線譜、それぞれの大きさ
HALF = 5                                  # 線と間の間隔（半分）。線と線の間は 10
BOTTOM_Y = 98                             # 第1線（一番下の線）の y 座標
TREBLE_BOTTOM = 4 * 7 + 2                 # ト音記号の第1線 = e1（ミ）
BASS_BOTTOM = 2 * 7 + 4                   # ヘ音記号の第1線 = G（ソ）

# 各調の主音のつづり：（五線上の文字 0=C～6=B, 変化 -1=♭ 0 +1=♯）。KEYS と同じ順番
TONIC_SPELL = [(0, 0), (1, -1), (1, 0), (2, -1), (2, 0), (3, 0), (3, 1), (4, 0), (5, -1), (5, 0), (6, -1), (6, 0),
               (0, 0), (0, 1), (1, 0), (2, -1), (2, 0), (3, 0), (3, 1), (4, 0), (4, 1), (5, 0), (6, -1), (6, 0)]
NATURAL_PC = [0, 2, 4, 5, 7, 9, 11]      # 幹音（C D E F G A B）の音名番号
ACC_TEXT = {1: "♯", -1: "♭", 0: "♮", 2: "𝄪", -2: "𝄫"}

# 調号の位置（ト音記号での段の番号）。♯は F C G D A E B、♭は B E A D G C F の順に書く
SHARP_SIG_STEPS = [38, 35, 39, 36, 33, 37, 34]
FLAT_SIG_STEPS = [34, 37, 33, 36, 32, 35, 31]
SHARP_ORDER = [3, 0, 4, 1, 5, 2, 6]       # F C G D A E B（文字の番号）
FLAT_ORDER = [6, 2, 5, 1, 4, 0, 3]        # B E A D G C F

# 音部記号：（第1線の段の番号, 調号を書くときのずらし, 記号の文字, 文字の大きさ, 記号の中心の段）
CLEFS = {
    "treble": (4 * 7 + 2, 0, "\U0001D11E", 44, 4),    # ト音記号：第1線 = e1
    "alto": (3 * 7 + 3, -7, "\U0001D121", 32, 4),     # ハ音記号（アルト）：第1線 = f
    "bass": (2 * 7 + 4, -14, "\U0001D122", 30, 6),    # ヘ音記号：第1線 = G
}
# 楽器（GM音色番号）ごとの音部記号。ここに無い楽器はト音記号、鍵盤楽器などは音の高さで自動
BASS_CLEF_PROGRAMS = set(range(32, 40)) | {42, 43, 47, 57, 58, 70}   # ベース類・チェロ・コントラバス・ティンパニ・トロンボーン・チューバ・ファゴット
ALTO_CLEF_PROGRAMS = {41}                                            # ヴィオラ
AUTO_CLEF_PROGRAMS = set(range(0, 8)) | set(range(16, 24)) | {46}    # ピアノ・オルガン・ハープ

MAJOR_STEPS = [0, 2, 4, 5, 7, 9, 11, 12]       # 長音階：主音からの半音の数
MINOR_STEPS = [0, 2, 3, 5, 7, 8, 10, 12]       # 短音階（自然的短音階）

VERSION = "1.1"


def find_help_file(name):
    """ヘルプのファイルの場所を探す。exe にしたときは、exe の中に同梱した場所を見る"""
    here = os.path.dirname(os.path.abspath(__file__))
    places = [getattr(sys, "_MEIPASS", ""), here, os.path.join(here, "..")]
    for place in places:
        path = os.path.join(place, name)
        if place and os.path.exists(path):
            return path
    return None


class MirrorCanvas:
    """Canvas に描く図形を、x = cx の縦線を軸に左右反転して描くための小さな仲介役"""

    def __init__(self, canvas, cx):
        self.canvas, self.cx = canvas, cx

    def _flip(self, coords):
        return [2 * self.cx - v if i % 2 == 0 else v for i, v in enumerate(coords)]

    def create_polygon(self, *coords, **options):
        return self.canvas.create_polygon(*self._flip(coords), **options)

    def create_oval(self, x0, y0, x1, y1, **options):
        fx0, fx1 = 2 * self.cx - x1, 2 * self.cx - x0
        return self.canvas.create_oval(fx0, y0, fx1, y1, **options)


class SolfegeApp(SolfegeWindow):
    """ステップ2の画面に、出題と解答の機能を加えたもの（TForm1 を継承した TForm2 のイメージ）"""

    def __init__(self, root):
        # ---- 状態を表す変数（Delphi ならフォームの private 欄に並べるもの） ----
        # 部品を作る前に用意しておく必要があるので、inherited（super）より先に書きます。
        self.question = []            # 出題した音列（鍵盤のMIDI番号）
        self.answers = []             # 入力された答え
        self.player_job = None        # 再生用タイマーの番号（Delphi の TTimer にあたる）
        self.playing_note = None      # 再生中に鳴っている音
        self.continuous = False       # 「鳴らしておく」の最中か
        self.queue = []
        self.command_keys_held = set()     # 押しっぱなしで何度も出題しないための記録

        # ---- 画面の部品の値（tkinter の変数。画面と自動で連動する） ----
        self.count = tk.IntVar(value=1)       # 音数（元は1～13。楽譜に収まるよう1～8にした）
        self.tempo = tk.IntVar(value=80)      # テンポ（元の TempBar、10～180）
        self.rest = tk.BooleanVar(value=False)       # 休符
        self.show_q = tk.BooleanVar(value=False)     # 問題を表示
        self.show_a = tk.BooleanVar(value=True)      # 解答を表示
        self.show_c = tk.BooleanVar(value=True)      # 合否を表示
        self.enter = tk.BooleanVar(value=True)       # 入力
        self.ref_first = tk.BooleanVar(value=False)  # 出題の前に主音を鳴らす（相対音感の練習用）
        self.reference_note = 60                     # 基準音（最初はハ長調の主音 = 真ん中のド c1）
        self.use_flats = False                       # 楽譜の臨時記号を♭で書くか
        self.key_index = 0                           # 選ばれている調（KEYS の番号、最初はハ長調）
        self.key_chosen = False                      # 調の一覧から選んだことがあるか
        self.program_no = 0                          # 選ばれている音色（GM番号）
        self.staff_q = tk.BooleanVar(value=False)    # 左の楽譜（問題）を表示する
        self.staff_a = tk.BooleanVar(value=True)     # 右の楽譜（解答）を表示する

        super().__init__(root)        # Delphi の inherited Create; にあたる（ここで build_widgets と layout が呼ばれる）
        root.title(tr("title", version=VERSION))
        self.tonic_pc = 0             # 最初はハ長調：ドの鍵盤に主音の印
        self.refresh_colors()
        self.draw_staff()
        self.build_menu()

        # ショートカット（元のメニューと同じ F1・F2・F4）
        # ボタンの (N)(R)(I)(C) は、下の key_down で N・R・I・C のキーとして受け取ります。
        root.bind("<F1>", lambda e: self.show_help())
        root.bind("<F2>", lambda e: self.next_question())
        root.bind("<F4>", lambda e: self.repeat_question())

    # =================================================================
    #  画面づくり：ステップ2の部品に、練習・答え合わせ・調の枠を足す
    # =================================================================
    def build_widgets(self):
        super().build_widgets()       # 鍵盤・音域・音色の枠はステップ2のものを使う
        root = self.root

        # ---- 練習（出題の操作） ----
        f = self.practice_frame = tk.LabelFrame(root, text=tr("practice"), padx=8, pady=6)
        tk.Button(f, text=tr("next"), width=11, height=2,
                  command=self.next_question).grid(row=0, column=0, padx=(0, 4), pady=(0, 6))
        tk.Button(f, text=tr("repeat"), width=11, height=2,
                  command=self.repeat_question).grid(row=0, column=1, pady=(0, 6))
        row = tk.Frame(f)
        row.grid(row=1, column=0, columnspan=2, sticky="w")
        tk.Label(row, text=tr("count")).pack(side="left")
        tk.Spinbox(row, from_=1, to=8, width=3, textvariable=self.count,
                   state="readonly").pack(side="left", padx=(4, 14))
        tk.Checkbutton(row, text=tr("rest"), variable=self.rest).pack(side="left")
        row = tk.Frame(f)
        row.grid(row=2, column=0, columnspan=2, sticky="w")
        tk.Label(row, text=tr("tempo")).pack(side="left", anchor="s", pady=(0, 4))
        tk.Scale(row, from_=10, to=180, orient="horizontal", length=170,
                 variable=self.tempo).pack(side="left", padx=(4, 0))
        tk.Button(f, text=tr("tonic"), width=11,
                  command=self.play_reference).grid(row=3, column=0, pady=(8, 0), sticky="w")
        tk.Checkbutton(f, text=tr("tonic_first"), variable=self.ref_first).grid(
            row=3, column=1, pady=(8, 0), sticky="w")

        # ---- 鍵盤の左右の飾り：ロマン派の時代を思わせる、楕円の額に入った横顔のシルエット ----
        self.cameo_left = self.make_cameo(root, "man", "Träumerei")
        self.cameo_right = self.make_cameo(root, "woman", "Romanze")

        # ---- 楽譜（五線譜）：左が問題、右が解答。それぞれ表示するかどうかを選べる ----
        f = self.staff_frame = tk.LabelFrame(root, text=tr("score"), padx=4, pady=2)
        self.staff_q_canvas = self.make_staff(f, 0, tr("staff_q"), self.staff_q)
        self.staff_a_canvas = self.make_staff(f, 1, tr("staff_a"), self.staff_a)

        # ---- 答え合わせ（元の question / answersL / check ラベル） ----
        f = self.result_frame = tk.LabelFrame(root, text=tr("check"), padx=8, pady=6)
        self.show_labels = []
        for r, (text, var) in enumerate([(tr("question"), self.show_q), (tr("answer"), self.show_a), (tr("result"), self.show_c)]):
            tk.Checkbutton(f, text=text, variable=var,
                           command=self.update_display).grid(row=r, column=0, sticky="w", pady=4)
            lbl = tk.Label(f, text="", font=("Yu Gothic UI", 13), anchor="w", width=24,
                           wraplength=270, justify="left")
            lbl.grid(row=r, column=1, sticky="w")
            self.show_labels.append(lbl)
        tk.Checkbutton(f, text=tr("input"), variable=self.enter).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(8, 0))

        # ---- 調の一覧 ----
        f = self.key_frame = tk.LabelFrame(root, text=tr("key"), padx=6, pady=4)
        inner = tk.Frame(f)
        inner.pack(anchor="w")
        self.key_list = tk.Listbox(inner, height=9, width=18, exportselection=False)
        kscroll = tk.Scrollbar(inner, command=self.key_list.yview)
        self.key_list.config(yscrollcommand=kscroll.set)
        for name in tr("key_names"):
            self.key_list.insert("end", name)
        if self.key_chosen:                       # 作り直したときは、選んでいた調をもう一度選んでおく
            self.key_list.selection_set(self.key_index)
            self.key_list.see(self.key_index)
        self.key_list.pack(side="left")
        kscroll.pack(side="left", fill="y")
        self.key_list.bind("<<ListboxSelect>>", self.choose_key)

        # ---- 「鳴らしておく」は音色の一覧の下 ----
        self.ever_btn = tk.Button(self.sound_frame, text=tr("stop") if self.continuous else tr("keep"),
                                  command=self.toggle_continuous)
        self.ever_btn.pack(fill="x", pady=(6, 0))

    def layout(self):
        """画面全体の並べ方（ステップ2の layout を上書き）

            ┌─ 飾り ─┬──────── 鍵盤 ────────┬─ 飾り ─┐
            ├──────────────── 楽譜 ────────────────┤
            ├── 練習 ──┬─ 答え合わせ ─┬── 調 ──┬── 音色 ──┤
            │          │              ├───── 音域 ──────┤
        """
        pad = dict(padx=6, pady=6)
        self.cameo_left.grid(row=0, column=0, pady=(10, 2))
        self.kbd_frame.grid(row=0, column=1, columnspan=2, padx=10, pady=(10, 2))
        self.cameo_right.grid(row=0, column=3, pady=(10, 2))
        self.staff_frame.grid(row=1, column=0, columnspan=4, padx=10, pady=(2, 0))
        self.practice_frame.grid(row=2, column=0, rowspan=2, sticky="nsew", padx=(10, 6), pady=(6, 10))
        self.result_frame.grid(row=2, column=1, rowspan=2, sticky="nsew", padx=6, pady=(6, 10))
        self.key_frame.grid(row=2, column=2, sticky="nsew", **pad)
        self.sound_frame.grid(row=2, column=3, sticky="nsew", padx=(6, 10), pady=6)
        self.range_frame.grid(row=3, column=2, columnspan=2, sticky="ew", padx=(6, 10), pady=(0, 10))

    def build_menu(self):
        # 元の TMainMenu：実行 ／ ヘルプ　に、言語の切り替えを加えた
        bar = tk.Menu(self.root)
        run = tk.Menu(bar, tearoff=False)
        run.add_command(label=tr("menu_next"), accelerator="F2", command=self.next_question)
        run.add_command(label=tr("menu_repeat"), accelerator="F4", command=self.repeat_question)
        run.add_command(label=tr("menu_keep"), command=self.toggle_continuous)
        run.add_separator()
        run.add_command(label=tr("menu_quit"), command=self.close)
        bar.add_cascade(label=tr("menu_run"), menu=run)
        lang = tk.Menu(bar, tearoff=False)
        self.lang_var = tk.StringVar(value=i18n.current())
        for code, name in LANGUAGES.items():
            lang.add_radiobutton(label=name, value=code, variable=self.lang_var,
                                 command=lambda c=code: self.change_language(c))
        bar.add_cascade(label=tr("menu_lang"), menu=lang)
        hlp = tk.Menu(bar, tearoff=False)
        hlp.add_command(label=tr("menu_usage"), accelerator="F1", command=self.show_help)
        hlp.add_command(label=tr("menu_about"), command=self.about)
        bar.add_cascade(label=tr("menu_help"), menu=hlp)
        self.root.config(menu=bar)

    def change_language(self, code):
        """言語を切り替えて、画面を作り直す（問題・答え・設定はそのまま残る）"""
        if code == i18n.current():
            return
        i18n.set_language(code)
        self.rebuild()

    def rebuild(self):
        super().rebuild()             # 部品を作り直して並べる（ステップ2の rebuild）
        self.root.title(tr("title", version=VERSION))
        self.build_menu()
        self.refresh_colors()
        self.update_display()
        self.draw_staff()

    # =================================================================
    #  再生（元の StartT / durT / StopT の3つのタイマーの役目を root.after でまとめて行う）
    # =================================================================
    def beat_ms(self):
        return int(60000 / self.tempo.get())        # テンポ80なら1音 750ミリ秒

    def play_sequence(self, notes):
        """音列を順に鳴らす。画面が固まらないよう、Sleep ではなくタイマーで1音ずつ進める"""
        self.stop_playback()
        self.queue = list(notes)
        self.player_job = self.root.after(300, self.play_next)   # 少し間をおいて始める

    def play_next(self):
        if self.continuous:
            if not self.selected:
                self.toggle_continuous()
                return
            key = random.choice(sorted(self.selected))    # 選ばれた音から1つずつ選び続ける
            if self.show_q.get():
                self.show_labels[0].config(text=self.spelled_name(key + self.shift.get()))
                self.draw_staff(single=key)          # 左の楽譜にも、いま鳴っている音を書く
        elif self.queue:
            key = self.queue.pop(0)
            if key is None:                # None は「1拍休む」の印（基準音と問題の間の休み）
                self.player_job = self.root.after(self.beat_ms(), self.play_next)
                return
        else:
            self.player_job = None
            return
        sound = key + self.shift.get()
        self.midi.note_on(sound)
        self.playing_note = sound
        beat = self.beat_ms()
        self.player_job = self.root.after(int(beat * 0.9), self.end_note)

    def end_note(self):
        if self.playing_note is not None:
            self.midi.note_off(self.playing_note)
            self.playing_note = None
        beat = self.beat_ms()
        gap = int(beat * 0.1) + (beat if self.rest.get() else 0)   # 休符にチェックがあれば1拍休む
        self.player_job = self.root.after(gap, self.play_next)

    def stop_playback(self):
        if self.player_job is not None:
            self.root.after_cancel(self.player_job)
            self.player_job = None
        if self.playing_note is not None:
            self.midi.note_off(self.playing_note)
            self.playing_note = None
        self.queue = []

    # =================================================================
    #  ボタンの働き
    # =================================================================
    def next_question(self):
        if self.continuous:
            self.toggle_continuous()
        if not self.selected:
            messagebox.showinfo("Easy Solfege", tr("need_notes"))
            return
        choices = sorted(self.selected)
        self.question = [random.choice(choices) for _ in range(self.count.get())]
        self.answers = []
        self.update_display()
        self.play_sequence(self.with_reference(self.question))

    def with_reference(self, notes):
        """「出題の前にド」に印があれば、ド → 1拍休み → 問題 の順にする"""
        if self.ref_first.get():
            return [self.reference_note, None] + list(notes)
        return list(notes)

    def play_reference(self):
        """基準の主音を1回だけ鳴らす（元のソフトには無かった機能）"""
        if not self.continuous:
            self.play_sequence([self.reference_note])

    def choose_key(self, event):
        """調が選ばれたら、その音階の鍵盤（主音から1オクターブ上の主音まで）を出題用に選ぶ"""
        sel = self.key_list.curselection()
        if not sel:
            return
        self.key_index = sel[0]
        self.key_chosen = True
        jp, de, tonic, major = KEYS[sel[0]]
        start = 60 + tonic                         # 真ん中のド c1 から上で、最初に来る主音
        steps = MAJOR_STEPS if major else MINOR_STEPS
        self.selected = {start + st for st in steps}
        self.reference_note = start               # 「主音を鳴らす」もこの調の主音にする
        self.tonic_pc = tonic                     # 主音の鍵盤に、だいだい色の印を付ける
        self.refresh_colors()
        self.draw_staff()
        self.info.config(text=tr("key_info", name=tr("key_names")[sel[0]], tonic=self.describe_tonic(start)))

    def repeat_question(self):
        # 「もう一度」は再挑戦：それまでの答えと ●× を消してから、同じ問題を鳴らし直す
        if self.question and not self.continuous:
            self.answers = []
            self.update_display()
            self.play_sequence(self.with_reference(self.question))

    def toggle_continuous(self):
        """「鳴らしておく」と「止める」を切り替える（元の everB）"""
        if self.continuous:
            self.continuous = False
            self.stop_playback()
            self.ever_btn.config(text=tr("keep"))
            self.update_display()
        else:
            self.stop_playback()
            self.continuous = True
            self.ever_btn.config(text=tr("stop"))
            self.play_sequence([])

    # =================================================================
    #  解答の入力（ステップ2の press を上書きして、鍵盤を押したら答えとして記録する）
    # =================================================================
    def press(self, key_note):
        first_touch = key_note not in self.sounding
        super().press(key_note)                   # 音を出すのは親クラスの仕事（inherited）
        if (first_touch and self.enter.get() and not self.continuous
                and self.question and len(self.answers) < len(self.question)):
            self.answers.append(key_note)
            self.update_display()

    # ステップ2の key_down / key_up を上書きして、N・R・I・C・M をボタンの代わりに使えるようにする。
    # （Alt キーと一緒に押しても、そのまま押しても反応します）
    COMMAND_KEYS = ("n", "r", "i", "c", "m")

    def key_down(self, event):
        k = event.keysym.lower()
        if k in self.COMMAND_KEYS:
            if k not in self.command_keys_held:      # 押しっぱなしの連続入力は無視
                self.command_keys_held.add(k)
                if k == "n":
                    self.next_question()
                elif k == "r":
                    self.repeat_question()
                elif k == "c":
                    self.play_reference()
                elif k == "m":
                    # 「問題」の表示を切り替える（文字と左の楽譜を一緒に）
                    show = not self.show_q.get()
                    self.show_q.set(show)
                    self.staff_q.set(show)
                    self.update_display()
                else:
                    self.enter.set(not self.enter.get())
            return "break"      # Alt と一緒に押したときにメニューが開かないようにする
        return super().key_down(event)

    def key_up(self, event):
        self.command_keys_held.discard(event.keysym.lower())
        return super().key_up(event)

    def toggle_select(self, event):
        super().toggle_select(event)
        self.draw_staff()                         # 選んだ音が変わると音部記号が変わることがある

    def all_off(self):
        """音域を変えたとき（ステップ2の all_off）に、楽譜の音部記号も描き直す"""
        super().all_off()
        if hasattr(self, "staff_q_canvas"):
            self.draw_staff()

    def update_display(self):
        q_lbl, a_lbl, c_lbl = self.show_labels
        if self.continuous:
            return
        q_lbl.config(text="  ".join(self.spelled_name(n) for n in self.question) if self.show_q.get() else "")
        a_lbl.config(text="  ".join(self.spelled_name(n) for n in self.answers) if self.show_a.get() else "")
        if self.show_c.get():
            marks = ["●" if a == q else "×" for a, q in zip(self.answers, self.question)]
            c_lbl.config(text="   ".join(marks))
        else:
            c_lbl.config(text="")
        self.draw_staff()

    # =================================================================
    #  五線譜（Canvas に線・音符・記号を描く）
    # =================================================================
    def key_spelling(self):
        """選ばれている調の音階のつづりと調号を計算する
        戻り値：（音名番号 → (文字, 変化) の辞書, 調号 = 文字 → 変化 の辞書）"""
        jp, de, tonic, major = KEYS[self.key_index]
        letter0, _ = TONIC_SPELL[self.key_index]
        steps = (MAJOR_STEPS if major else MINOR_STEPS)[:7]
        scale = {}
        for i, st in enumerate(steps):
            pc = (tonic + st) % 12
            letter = (letter0 + i) % 7                     # 音階は文字（C D E …）を1つずつ進む
            alter = (pc - NATURAL_PC[letter] + 6) % 12 - 6  # 幹音からいくつずれているか
            scale[pc] = (letter, alter)
        signature = {letter: alter for letter, alter in scale.values() if alter}
        return scale, signature

    def spell(self, midi):
        """MIDI番号 → （文字 0=C～6=B, 変化 -1=♭ 0 +1=♯, 調号）。選ばれている調に合わせてつづる"""
        scale, signature = self.key_spelling()
        pc = midi % 12
        if pc in scale:                                    # 音階の音は、調に合ったつづりで
            letter, alter = scale[pc]
        else:                                              # 音階外の音は、♭の調なら♭、ほかは♯で
            flats = any(v < 0 for v in signature.values())
            letter, acc = (FLAT_SPELL if flats else SHARP_SPELL)[pc]
            alter = {"♯": 1, "♭": -1, "": 0}[acc]
        return letter, alter, signature

    def spelled_name(self, midi):
        """答え合わせの欄に書く音名（日本語は ド レ ミ、英語は C D E。調に合わせて ♯・♭ を付ける）"""
        letter, alter, _ = self.spell(midi)
        return tr("letters")[letter] + {1: "♯", -1: "♭", 2: "𝄪", -2: "𝄫"}.get(alter, "")

    def describe_tonic(self, midi):
        """主音の説明（日本語はドイツ音名 c1・es1 のように、英語は C4・E♭4 のように）"""
        letter, alter, _ = self.spell(midi)
        natural = midi - alter                    # C♭ や B♯ でもオクターブの番号がずれないように
        if i18n.current() == "ja":
            base = "cdefgah"[letter]
            if alter == 1:
                base += "is"
            elif alter == -1:
                base = {"e": "es", "a": "as", "h": "b"}.get(base, base + "es")
            return f"{base}{natural // 12 - 4}"
        return f"{self.spelled_name(midi)}{natural // 12 - 1}"

    def staff_step(self, midi):
        """MIDI番号 → （五線上の段の番号, 書くべき臨時記号）。段の番号は C=0 から幹音ごとに1ずつ増える"""
        letter, alter, signature = self.spell(midi)
        natural = midi - alter                             # 幹音にしたときの高さ（C♭やB♯でオクターブがずれないように）
        step = (natural // 12 - 1) * 7 + letter
        # 調号と同じ変化なら臨時記号は書かない。調号と違えば ♯・♭・♮ を書く
        acc_text = "" if alter == signature.get(letter, 0) else ACC_TEXT[alter]
        return step, acc_text

    def current_clef(self):
        """楽器に合わせて音部記号を選ぶ。鍵盤楽器などは、出題に使う音の高さで自動"""
        p = self.program_no
        if p in BASS_CLEF_PROGRAMS:
            return "bass"
        if p in ALTO_CLEF_PROGRAMS:
            return "alto"
        if p in AUTO_CLEF_PROGRAMS:
            heights = sorted(n + self.shift.get() for n in self.selected) or [60]
            return "bass" if heights[len(heights) // 2] < 60 else "treble"
        return "treble"

    def change_program(self, event):
        """音色を変えたら（ステップ2の処理に加えて）楽譜の音部記号も変える"""
        super().change_program(event)
        sel = self.listbox.curselection()
        if sel:
            self.program_no = sel[0]
        self.draw_staff()

    # =================================================================
    #  飾りの肖像（楕円の額と横顔のシルエット）
    #  特定の人物の似顔絵ではなく、19世紀ロマン派の時代の装いを思わせる横顔を、
    #  楕円・多角形・曲線だけで描いています。
    # =================================================================
    def make_cameo(self, parent, kind, caption):
        W, H = 150, 178
        c = tk.Canvas(parent, width=W, height=H, highlightthickness=0, bg=parent.cget("bg"))
        cx, cy, rx, ry = W / 2, 80, 56, 72
        # 額縁：金色の太い楕円と、内側の細い線
        c.create_oval(cx - rx - 7, cy - ry - 7, cx + rx + 7, cy + ry + 7, fill="#c9a24a", outline="#8a6a1f", width=2)
        c.create_oval(cx - rx - 2, cy - ry - 2, cx + rx + 2, cy + ry + 2, outline="#f0d98a", width=2)
        # 背景：淡いクリーム色（中央ほど明るく見えるように楕円を重ねる）
        for i, color in enumerate(["#e8dcc0", "#efe5cc", "#f5eed9"]):
            c.create_oval(cx - rx + i * 8, cy - ry + i * 10, cx + rx - i * 8, cy + ry - i * 10,
                          fill=color, outline="")
        ink = "#3a2e2a"
        self.cameo_ellipse = (cx, cy, rx, ry)
        # 左の紳士は右向き、右の婦人は左向きにして、鍵盤をはさんで向かい合わせる。
        # 描く関数はそのままに、左右を反転する「鏡」を通して描く。
        mirror = MirrorCanvas(c, cx)
        if kind == "man":
            self.draw_gentleman(mirror, cx, cy, ink)
        else:
            self.draw_lady(mirror, cx, cy, ink)
        # 額の下の飾り文字
        c.create_text(cx, H - 10, text=caption, fill="#6b5420", font=("Georgia", 10, "italic"))
        return c

    def bust_points(self, shoulders):
        """肩の線（左から右へ）のあと、額の楕円の下側をたどって左に戻る点の並びを作る"""
        import math
        cx, cy, rx, ry = self.cameo_ellipse
        pts = []
        for x, y in shoulders:
            pts += [x, y]
        x_right, y_right = shoulders[-1]
        x_left, y_left = shoulders[0]
        a1 = math.atan2((y_right - cy) / ry, (x_right - cx) / rx)   # 楕円上の角度（右の肩）
        a2 = math.atan2((y_left - cy) / ry, (x_left - cx) / rx)     # 楕円上の角度（左の肩）
        for i in range(17):
            a = a1 + (a2 - a1) * i / 16
            pts += [cx + (rx - 1) * math.cos(a), cy + (ry - 1) * math.sin(a)]
        return pts

    def draw_gentleman(self, c, cx, cy, ink):
        """紳士の横顔（左向きに描き、鏡で右向きにする）：豊かな髪、もみあげ、高い襟とクラヴァット（ネクタイ）"""
        # 肩と上着（下の縁は額の楕円に沿わせる）
        c.create_polygon(*self.bust_points([(cx - 38, cy + 40), (cx - 8, cy + 28),
                                            (cx + 22, cy + 30), (cx + 40, cy + 42)]), fill=ink, outline="")
        # 首
        c.create_polygon(cx - 6, cy + 4, cx + 14, cy + 6, cx + 16, cy + 32, cx - 8, cy + 32, fill=ink)
        # 白い襟とクラヴァット
        c.create_polygon(cx - 12, cy + 28, cx - 2, cy + 22, cx + 8, cy + 34, cx - 4, cy + 40,
                         fill="#f5eed9", outline="")
        c.create_polygon(cx - 6, cy + 32, cx + 4, cy + 30, cx + 2, cy + 44, fill=ink)
        # 頭と顔の輪郭（左向き：額・鼻・唇・あご）
        c.create_polygon(cx + 20, cy - 40, cx - 6, cy - 44, cx - 20, cy - 32, cx - 22, cy - 20,
                         cx - 30, cy - 8, cx - 24, cy - 4, cx - 25, cy + 2, cx - 21, cy + 5,
                         cx - 22, cy + 10, cx - 14, cy + 16, cx - 2, cy + 16, cx + 6, cy + 8,
                         cx + 22, cy + 6, cx + 26, cy - 14, fill=ink, smooth=True)
        # 波打つ髪ともみあげ
        c.create_polygon(cx - 18, cy - 38, cx - 4, cy - 52, cx + 18, cy - 50, cx + 32, cy - 36,
                         cx + 30, cy - 10, cx + 24, cy + 4, cx + 12, cy - 4, cx + 8, cy - 26,
                         cx - 10, cy - 30, fill=ink, smooth=True)

    def draw_lady(self, c, cx, cy, ink):
        """婦人の横顔（右向きに描き、鏡で左向きにする）：中央分けの髪を後ろでまとめた髷（まげ）、レースの襟"""
        # 肩とドレス（下の縁は額の楕円に沿わせる）
        c.create_polygon(*self.bust_points([(cx - 40, cy + 44), (cx - 20, cy + 32),
                                            (cx + 10, cy + 30), (cx + 38, cy + 42)]), fill=ink, outline="")
        # 首
        c.create_polygon(cx + 6, cy + 4, cx - 12, cy + 6, cx - 14, cy + 34, cx + 8, cy + 34, fill=ink)
        # レースの襟（小さな白い丸を並べる）
        for i in range(7):
            x = cx - 18 + i * 6
            c.create_oval(x - 3, cy + 30 - abs(i - 3), x + 3, cy + 36 - abs(i - 3), fill="#f5eed9", outline="")
        # 顔の輪郭（右向き：額・鼻・唇・あご）
        c.create_polygon(cx - 18, cy - 38, cx + 6, cy - 42, cx + 18, cy - 30, cx + 20, cy - 18,
                         cx + 27, cy - 6, cx + 21, cy - 3, cx + 22, cy + 3, cx + 18, cy + 6,
                         cx + 19, cy + 10, cx + 12, cy + 16, cx, cy + 16, cx - 8, cy + 8,
                         cx - 20, cy + 4, cx - 24, cy - 16, fill=ink, smooth=True)
        # なめらかに分けた髪と、後ろの髷
        c.create_polygon(cx + 14, cy - 36, cx + 2, cy - 48, cx - 18, cy - 46, cx - 30, cy - 32,
                         cx - 30, cy - 10, cx - 20, cy + 0, cx - 12, cy - 12, cx - 2, cy - 30,
                         fill=ink, smooth=True)
        c.create_oval(cx - 44, cy - 30, cx - 18, cy - 4, fill=ink, outline="")
        # 髪飾り（小さな花）
        for dx, dy in [(-34, -32), (-28, -35), (-31, -27)]:
            c.create_oval(cx + dx - 3, cy + dy - 3, cx + dx + 3, cy + dy + 3, fill="#f0d98a", outline="")

    def make_staff(self, parent, column, title, var):
        """見出しのチェックボックスと五線譜の Canvas をひと組つくる"""
        box = tk.Frame(parent)
        box.grid(row=0, column=column, padx=(0 if column == 0 else 6, 0))
        tk.Checkbutton(box, text=title, variable=var, command=self.draw_staff).pack(anchor="w")
        canvas = tk.Canvas(box, width=STAFF_W, height=STAFF_H, bg="white", highlightthickness=0)
        canvas.pack()
        return canvas

    def draw_staff(self, single=None):
        """左右の五線譜を描き直す"""
        shift = self.shift.get()
        clef = self.current_clef()

        # 左：問題（「鳴らしておく」の最中は、いま鳴っている1音だけ）
        if single is not None:
            q_notes = [(single + shift, "black")]
        else:
            q_notes = [(n + shift, "black") for n in self.question]
        self.draw_one_staff(self.staff_q_canvas, q_notes if self.staff_q.get() else [], clef,
                            hidden=not self.staff_q.get())

        # 右：解答（正解は緑、まちがいは赤。「合否」を表示しないときは青）
        a_notes = []
        for i, n in enumerate(self.answers):
            if self.show_c.get():
                ok = i < len(self.question) and n == self.question[i]
                color = "#1f9d55" if ok else "#d93025"
            else:
                color = "#2a6fd6"
            a_notes.append((n + shift, color))
        self.draw_one_staff(self.staff_a_canvas, a_notes if self.staff_a.get() else [], clef,
                            hidden=not self.staff_a.get())

    def draw_one_staff(self, c, notes, clef, hidden=False):
        """1つの Canvas に五線・音部記号・調号・音符を描く"""
        c.delete("all")
        bottom, sig_shift, glyph, size, center = CLEFS[clef]
        y_of = lambda step: BOTTOM_Y - (step - bottom) * HALF
        for i in range(5):
            y = BOTTOM_Y - i * 2 * HALF
            c.create_line(10, y, STAFF_W - 10, y, fill="#444")
        # 音部記号（Windows の Segoe UI Symbol にある音楽記号の文字を使う）
        c.create_text(32, BOTTOM_Y - center * HALF, text=glyph, font=("Segoe UI Symbol", size))
        # 調号
        scale, signature = self.key_spelling()
        x = 52
        sharps = [l for l in SHARP_ORDER if signature.get(l) == 1]
        flats = [l for l in FLAT_ORDER if signature.get(l) == -1]
        for letter in sharps:
            step = SHARP_SIG_STEPS[SHARP_ORDER.index(letter)] + sig_shift
            c.create_text(x, y_of(step), text="♯", font=("Segoe UI Symbol", 12))
            x += 8
        for letter in flats:
            step = FLAT_SIG_STEPS[FLAT_ORDER.index(letter)] + sig_shift
            c.create_text(x, y_of(step) - 2, text="♭", font=("Segoe UI Symbol", 12))
            x += 8
        if hidden:
            c.create_text(STAFF_W / 2 + 25, BOTTOM_Y - 4 * HALF, text=tr("hidden"), fill="#aaa")
            return
        if not notes:
            return
        start = x + 22                                    # 調号のあとから音符を書く
        step_x = min(32, (STAFF_W - start - 14) / max(len(notes), 1))
        for i, (midi, color) in enumerate(notes):
            self.draw_note(c, midi, start + i * step_x, color, y_of, bottom)

    def draw_note(self, c, midi, x, color, y_of, bottom):
        """4分音符をひとつ書く（加線・臨時記号・符幹も）"""
        step, acc = self.staff_step(midi)
        y = y_of(step)
        top = bottom + 8                         # 第5線の段
        # 加線（五線の外に出た音のための短い線）
        for s in range(bottom - 2, step - 1, -2):
            c.create_line(x - 9, y_of(s), x + 9, y_of(s), fill="#444")
        for s in range(top + 2, step + 1, 2):
            c.create_line(x - 9, y_of(s), x + 9, y_of(s), fill="#444")
        # 符頭（少し傾いた楕円の代わりに、横長の楕円）
        c.create_oval(x - 6, y - HALF + 1, x + 6, y + HALF - 1, fill=color, outline=color)
        # 符幹：第3線より下なら上向き、上なら下向き
        if step < bottom + 4:
            c.create_line(x + 5.5, y, x + 5.5, y - 30, fill=color, width=1.3)
        else:
            c.create_line(x - 5.5, y, x - 5.5, y + 30, fill=color, width=1.3)
        # 臨時記号
        if acc:
            c.create_text(x - 14, y, text=acc, fill=color, font=("Segoe UI Symbol", 12))

    # =================================================================
    #  ヘルプ
    # =================================================================
    def show_help(self):
        win = tk.Toplevel(self.root)
        win.title(tr("help_title"))
        text = tk.Text(win, width=90, height=32, wrap="char", font=("", 11))
        scroll = tk.Scrollbar(win, command=text.yview)
        text.config(yscrollcommand=scroll.set)
        text.pack(side="left", fill="both", expand=True)
        scroll.pack(side="left", fill="y")
        content = tr("help_missing")
        help_file = find_help_file(tr("help_file")) or find_help_file("solfegehelp.txt")
        for enc in ("utf-8", "cp932"):        # 昔のファイルは Shift_JIS（cp932）のこともある
            if help_file is None:
                break
            try:
                with open(help_file, encoding=enc) as f:
                    content = f.read()
                break
            except (OSError, UnicodeDecodeError):
                continue
        text.insert("1.0", content)
        text.config(state="disabled")

    def about(self):
        messagebox.showinfo(tr("about_title"), tr("about", version=VERSION))

    def close(self):
        self.continuous = False
        self.stop_playback()
        super().close()


if __name__ == "__main__":
    root = tk.Tk()
    SolfegeApp(root)
    root.mainloop()
