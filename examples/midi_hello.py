# -*- coding: utf-8 -*-
# =====================================================================
#  midi_hello.py   ソルフェージュ Python版の出発点（ステップ1）
#  Windows の MIDI 音源で「ドレミファソラシド」を鳴らすだけのプログラム
#
#  Delphi版と同じく winmm.dll の midiOut～ 関数を直接呼び出します。
#  （Python に最初から付いている ctypes という仕組みを使うので、
#    追加のインストールは不要です）
#
#  実行のしかた：このファイルをダブルクリック、
#               またはコマンドプロンプトで  python midi_hello.py
# =====================================================================

import ctypes       # Delphi の external 宣言にあたる機能（DLL の関数を呼ぶ）
import time         # Delphi の Sleep にあたる time.sleep を使うため

# --- winmm.dll を読み込む ---------------------------------------------
# Delphi では uses MMSystem; と書けば使えた関数群です。
winmm = ctypes.WinDLL("winmm")

# --- MIDI 出力を開く ---------------------------------------------------
# Delphi:  var h: HMIDIOUT;  midiOutOpen(@h, 0, 0, 0, CALLBACK_NULL);
# Python では「ハンドルを入れる箱」を ctypes で用意し、その番地を渡します。
handle = ctypes.c_void_p()                     # var h: HMIDIOUT; に相当
result = winmm.midiOutOpen(ctypes.byref(handle), 0, None, None, 0)
if result != 0:                                # 0 = MMSYSERR_NOERROR
    print("MIDI 音源を開けませんでした。エラー番号:", result)
    raise SystemExit

# --- 短いMIDIメッセージを送る関数 -------------------------------------
# MIDI のメッセージは 3 バイト（命令・データ1・データ2）を
# ひとつの整数にまとめて midiOutShortMsg に渡します。
#   Delphi:  midiOutShortMsg(h, status or (data1 shl 8) or (data2 shl 16));
def send(status, data1, data2=0):
    msg = status | (data1 << 8) | (data2 << 16)   # shl は << 、or は | です
    winmm.midiOutShortMsg(handle, msg)

# --- 音色を選ぶ --------------------------------------------------------
# 0xC0 = プログラムチェンジ（音色の変更）。番号は Delphi版のリストと同じ並びで 0 始まり。
# 0 = AcousticGrandPiano、42 = Cello、73 = Flute、89 = Pad2(warm)
CELLO = 42
send(0xC0, CELLO)

# --- 音を鳴らす --------------------------------------------------------
# 0x90 = ノートオン（鍵盤を押す）、0x80 = ノートオフ（鍵盤を離す）
# 音の高さは MIDI ノート番号：60 = 真ん中のド(c1)、1 増えるごとに半音上がる
def play(note, seconds=0.5, velocity=100):
    send(0x90, note, velocity)    # 押す（velocity は強さ 1～127）
    time.sleep(seconds)           # Delphi の Sleep(500) と同じ（こちらは秒単位）
    send(0x80, note, 0)           # 離す

# ドレミファソラシド（Delphi の配列定数 const Scale: array[0..7] of Byte = (...) にあたる）
scale = [60, 62, 64, 65, 67, 69, 71, 72]
names = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ", "ド"]

# Delphi:  for i := 0 to 7 do ...
# Python は zip で 2 つのリストを同時にたどれます。begin～end の代わりに字下げで範囲を表します。
for note, name in zip(scale, names):
    print(name, note)
    play(note)

# --- 後片付け ----------------------------------------------------------
# Delphi:  midiOutClose(h);  （FormClose で呼んでいたはずの処理）
winmm.midiOutClose(handle)
print("おわり")
