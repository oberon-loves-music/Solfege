# -*- coding: utf-8 -*-
# =====================================================================
#  Solfege.pyw   Easy Solfege の起動用ファイル
#
#  拡張子が .pyw のファイルは、ダブルクリックすると黒いコマンドプロンプトの
#  画面を出さずに起動します（pythonw.exe で実行されるため）。
#  本体は同じディレクトリーの solfege_app.py です。
#  exe を作るときも、このファイルを入口にします（build_exe.bat を参照）。
# =====================================================================

import os
import sys
import traceback
import tkinter as tk
from tkinter import messagebox

# このファイルのある場所を作業ディレクトリーにして、同じ場所の部品を読めるようにする
here = os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path.insert(0, here)

try:
    from solfege_app import SolfegeApp
    root = tk.Tk()
    SolfegeApp(root)
    root.mainloop()
except Exception:
    # .pyw ではエラーの文字が画面に出ないので、ウィンドウで知らせる
    messagebox.showerror("Easy Solfege", "起動できませんでした。 / Could not start.\n\n" + traceback.format_exc())
