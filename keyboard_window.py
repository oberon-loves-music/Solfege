# -*- coding: utf-8 -*-
# =====================================================================
#  keyboard_window.py   Easy Solfege Python版：鍵盤の画面
#  鍵盤の画面を作り、マウスとパソコンのキーボードで弾けるようにする
#
#  元の Solfege.exe（Delphi）の画面から取り出した配置をそのまま使っています。
#    ・白鍵21・黒鍵14（左端が a0 = MIDI 57）、白鍵の幅25・間隔24、高さ113
#    ・左クリック＝音を出す、右クリック＝出題に含める／含めないの切り替え（含める鍵盤に●印）
#    ・キーボード：白鍵 A S D F G H J K L ;   黒鍵 W E T Y U O P（元と同じ）
#    ・音域（さらに低い～さらに高い）と音色（GM 128種）の選択
#
#  画面部品は Python 標準の tkinter を使います（Delphi の VCL にあたるもの）。
#  同じディレクトリーに midi_out.py が必要です。
# =====================================================================

import tkinter as tk                 # 画面部品（Delphi の Forms, StdCtrls など）
from midi_out import MidiOut, GM_NAMES
import i18n
from i18n import tr

# --- 鍵盤の寸法（Solfege.exe のフォームから取り出した値） ----------------
KEY_LEFT = 62                         # 一番左の白鍵（a0）の x 座標
KEY_TOP = 8
WHITE_STEP, WHITE_W, WHITE_H = 24, 25, 113
BLACK_W, BLACK_H, BLACK_OFFSET = 17, 65, 16

# --- 音名 ----------------------------------------------------------------
GERMAN = ["c", "cis", "d", "dis", "e", "f", "fis", "g", "gis", "a", "ais", "h"]
SOLFA = ["ド", "ド#", "レ", "レ#", "ミ", "ファ", "ファ#", "ソ", "ソ#", "ラ", "ラ#", "シ"]
ENGLISH = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"]


def note_name(note):
    """MIDI番号をドイツ音名＋オクターブ番号にする。60 → 'c1'、57 → 'a0'（元の鍵盤の名前と同じ付け方）"""
    return f"{GERMAN[note % 12]}{(note - 48) // 12}"


# --- 鍵盤の一覧を作る ------------------------------------------------------
# Delphi では TShape を35個フォームに並べていましたが、ここでは計算で作ります。
# 白鍵：a0 から始めて A B C D E F G の順に 21個。次の白鍵までの半音の数は下のとおり。
STEP_TO_NEXT_WHITE = {"a": 2, "h": 1, "c": 2, "d": 2, "e": 1, "f": 2, "g": 2}

keys = []        # 各鍵盤の情報を辞書（Delphi の record にあたる）で入れるリスト
note = 57        # a0
for i in range(21):
    letter = GERMAN[note % 12]
    x = KEY_LEFT + i * WHITE_STEP
    keys.append({"note": note, "black": False, "x": x})
    # 黒鍵は「ラ・ド・レ・ファ・ソ」の白鍵のすぐ右にある（最後の白鍵の右には無い）
    if letter in ("a", "c", "d", "f", "g") and i < 20:
        keys.append({"note": note + 1, "black": True, "x": x + BLACK_OFFSET})
    note += STEP_TO_NEXT_WHITE[letter]

# パソコンのキーボードの割り当て（元の Solfege.exe と同じ、c1 から e2 までの約1オクターブ半）
#   白鍵：A S D F G H J K L ;     黒鍵：W E T Y U O P
KEYMAP = {"a": 60, "w": 61, "s": 62, "e": 63, "d": 64, "f": 65, "t": 66, "g": 67,
          "y": 68, "h": 69, "u": 70, "j": 71, "k": 72, "o": 73, "l": 74, "p": 75,
          "semicolon": 76}
# 鍵盤に書く文字（キーの名前を、キーボードに印刷されている文字に直したもの）
KEYCAP = {"semicolon": ";"}

# 音域のラジオボタン（中音を基準に何半音ずらすか）
RANGE_SHIFTS = [-24, -12, 0, 12, 24]    # 名前（さらに低い～さらに高い）は i18n.py の "ranges"

# 色（選択中の鍵盤は本物の鍵盤と同じ白・黒。出題に使わない鍵盤は明るい灰色に沈める）
WHITE_ON, WHITE_OFF = "#ffffff", "#cfcfcf"
BLACK_ON, BLACK_OFF = "#1c1c1c", "#a3a3a3"
PRESSED = "#7fb8ff"                     # 押している間の色
DOT_SELECTED = "#2e9e5b"                # 出題に使う鍵盤の印（緑の点）
DOT_TONIC = "#e07b1f"                   # 主音の印（だいだい色の点）
FONT = ("Yu Gothic UI", 10)             # 画面全体の文字


class SolfegeWindow:
    """メイン画面。Delphi の TForm1 にあたるクラス。"""

    def __init__(self, root):
        self.root = root
        i18n.load()                   # 前回選んだ言語を読み込む
        root.title("Easy Solfege")
        root.resizable(False, False)
        root.option_add("*Font", FONT)          # すべての部品の文字をそろえる

        self.midi = MidiOut()
        self.selected = {60, 62, 64, 65, 67, 69, 71, 72}   # 初期設定：ドレミファソラシド
        self.sounding = {}            # 鳴っている鍵盤 → 実際に鳴らしたMIDI番号
        self.shift = tk.IntVar(value=0)
        self.tonic_pc = None          # 主音の音名番号（0=ド）。ステップ2では使わない
        if not hasattr(self, "program_no"):
            self.program_no = 0       # 選ばれている音色（GM番号）

        self.build_widgets()          # 部品を作る
        self.layout()                 # 部品を並べる（後のステップで並べ方だけを変えられるように分けてある）

        # ---- パソコンのキーボード（Delphi の KeyPreview + OnKeyDown / OnKeyUp） ----
        root.bind("<KeyPress>", self.key_down)
        root.bind("<KeyRelease>", self.key_up)
        root.protocol("WM_DELETE_WINDOW", self.close)      # Delphi の OnClose

    # =================================================================
    #  部品を作る。部品はまとまりごとに「枠（Frame）」に入れておき、並べ方は layout で決める
    # =================================================================
    def build_widgets(self):
        root = self.root
        # ---- 鍵盤と、いま鳴らした音の表示 ----
        self.kbd_frame = tk.Frame(root)
        self.canvas = tk.Canvas(self.kbd_frame, width=627, height=145, bg="#ece8dc",
                                highlightthickness=0)
        self.canvas.pack()
        self.info = tk.Label(self.kbd_frame, text=tr("play_prompt"), font=("Yu Gothic UI", 13))
        self.info.pack(pady=(2, 0))

        self.items = {}               # MIDI番号 → 鍵盤の四角形
        self.dots = {}                # MIDI番号 → 選択の印（点）
        # 白鍵を先に、黒鍵を後に描く（後から描いたものが上に重なる）
        for k in sorted(keys, key=lambda k: k["black"]):
            if k["black"]:
                box = (k["x"], KEY_TOP, k["x"] + BLACK_W, KEY_TOP + BLACK_H)
                cx, cy, r = k["x"] + BLACK_W / 2, KEY_TOP + BLACK_H - 26, 3.5
            else:
                box = (k["x"], KEY_TOP, k["x"] + WHITE_W, KEY_TOP + WHITE_H)
                cx, cy, r = k["x"] + WHITE_W / 2, KEY_TOP + WHITE_H - 28, 4.5
            self.items[k["note"]] = self.canvas.create_rectangle(*box, outline="#333")
            self.dots[k["note"]] = self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, width=0)
        self.key_of_item = {v: n for n, v in self.items.items()}

        # 鍵盤の上に、弾くためのキーの文字を書く
        caps = {}
        for sym, n in KEYMAP.items():
            caps.setdefault(n, []).append(KEYCAP.get(sym, sym.upper()))
        for k in keys:
            for j, text in enumerate(caps.get(k["note"], [])):
                if k["black"]:
                    x, y, color = k["x"] + BLACK_W / 2, KEY_TOP + BLACK_H - 10 - j * 13, "white"
                else:
                    x, y, color = k["x"] + WHITE_W / 2, KEY_TOP + WHITE_H - 10 - j * 13, "#555"
                self.canvas.create_text(x, y, text=text, fill=color, font=("Yu Gothic UI", 8))
        self.canvas.create_text(KEY_LEFT + 252, KEY_TOP + WHITE_H + 14, fill="#666",
                                text=tr("hint"))
        self.refresh_colors()

        # マウスの操作（Delphi の OnMouseDown / OnMouseUp）
        self.canvas.bind("<ButtonPress-1>", self.mouse_down)
        self.canvas.bind("<ButtonRelease-1>", self.mouse_up)
        self.canvas.bind("<ButtonPress-3>", self.toggle_select)

        # ---- 音域 ----
        self.range_frame = tk.LabelFrame(root, text=tr("range"), padx=6, pady=4)
        for text, value in zip(tr("ranges"), RANGE_SHIFTS):
            tk.Radiobutton(self.range_frame, text=text, variable=self.shift, value=value,
                           command=self.all_off).pack(side="left")

        # ---- 音色の一覧（Delphi の ListBox1） ----
        self.sound_frame = tk.LabelFrame(root, text=tr("sound"), padx=6, pady=4)
        self.right_panel = self.sound_frame      # ステップ3で、この枠の下に部品を足す
        list_frame = tk.Frame(self.sound_frame)  # 一覧とスクロールバーを横に並べるための枠
        list_frame.pack(anchor="w")
        self.listbox = tk.Listbox(list_frame, height=9, width=24, exportselection=False)
        scroll = tk.Scrollbar(list_frame, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=scroll.set)
        for i, name in enumerate(GM_NAMES):
            self.listbox.insert("end", f"{i:3d} {name}")
        self.listbox.pack(side="left")
        scroll.pack(side="left", fill="y")
        self.listbox.bind("<<ListboxSelect>>", self.change_program)
        self.listbox.selection_set(self.program_no)
        self.listbox.see(self.program_no)

    def layout(self):
        """枠を画面に並べる（ステップ3ではこのメソッドを上書きして並べ方を変える）"""
        self.kbd_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 4))
        self.range_frame.grid(row=1, column=0, sticky="nw", padx=10, pady=(4, 10))
        self.sound_frame.grid(row=1, column=1, sticky="ne", padx=10, pady=(4, 10))

    # --- 鍵盤の色と印を、出題に含むかどうかに合わせて塗り直す ---------------
    def refresh_colors(self):
        for k in keys:
            n = k["note"]
            on = n in self.selected
            if k["black"]:
                color = BLACK_ON if on else BLACK_OFF
            else:
                color = WHITE_ON if on else WHITE_OFF
            self.canvas.itemconfig(self.items[n], fill=color)
            dot = DOT_TONIC if (self.tonic_pc is not None and n % 12 == self.tonic_pc) else DOT_SELECTED
            self.canvas.itemconfig(self.dots[n], fill=dot, state="normal" if on else "hidden")

    # --- 音を出す・止める ---------------------------------------------------
    def press(self, key_note):
        if key_note in self.sounding:          # キーの押しっぱなしによる連続入力は無視
            return
        sound = key_note + self.shift.get()     # 音域の分だけずらして鳴らす
        self.midi.note_on(sound)
        self.sounding[key_note] = sound
        self.canvas.itemconfig(self.items[key_note], fill=PRESSED)
        self.info.config(text=self.describe_note(sound))

    def describe_note(self, sound):
        """いま鳴らした音の説明（日本語はドイツ音名と階名、英語は C4 のような音名）"""
        if i18n.current() == "ja":
            return f"{note_name(sound)}   {SOLFA[sound % 12]}   （MIDI {sound}）"
        return f"{ENGLISH[sound % 12]}{sound // 12 - 1}   (MIDI {sound})"

    def rebuild(self):
        """言語を切り替えたときなどに、画面の部品を作り直す（音や設定はそのまま）"""
        self.all_off()
        for child in self.root.winfo_children():
            child.destroy()
        self.build_widgets()
        self.layout()

    def release(self, key_note):
        sound = self.sounding.pop(key_note, None)
        if sound is not None:
            self.midi.note_off(sound)
        self.refresh_colors()

    def all_off(self):
        for key_note in list(self.sounding):
            self.release(key_note)

    # --- マウス -------------------------------------------------------------
    def clicked_key(self, event):
        # マウスの位置に重なっている図形のうち、一番上にある「鍵盤」を探す
        # （鍵盤の上の文字をクリックしても、その鍵盤を押したことになるように）
        for item in reversed(self.canvas.find_overlapping(event.x, event.y, event.x, event.y)):
            if item in self.key_of_item:
                return self.key_of_item[item]
        return None

    def mouse_down(self, event):
        n = self.clicked_key(event)
        if n is not None:
            self.mouse_note = n
            self.press(n)

    def mouse_up(self, event):
        n = getattr(self, "mouse_note", None)
        if n is not None:
            self.release(n)
            self.mouse_note = None

    def toggle_select(self, event):
        n = self.clicked_key(event)
        if n is not None:
            # 集合（set）に入っていれば外し、無ければ加える（Delphi の集合型 in / + / - と同じ考え方）
            self.selected ^= {n}
            self.refresh_colors()

    # --- パソコンのキーボード ----------------------------------------------
    def key_down(self, event):
        n = KEYMAP.get(event.keysym.lower())
        if n is not None:
            self.press(n)

    def key_up(self, event):
        n = KEYMAP.get(event.keysym.lower())
        if n is not None:
            self.release(n)

    # --- 音色 ---------------------------------------------------------------
    def change_program(self, event):
        sel = self.listbox.curselection()
        if sel:
            self.program_no = sel[0]
            self.midi.program(sel[0])

    # --- 終了 ---------------------------------------------------------------
    def close(self):
        self.midi.close()
        self.root.destroy()


# Delphi の .dpr（Application.Initialize; Application.CreateForm(...); Application.Run;）にあたる部分
if __name__ == "__main__":
    root = tk.Tk()
    SolfegeWindow(root)
    root.mainloop()
