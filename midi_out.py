# -*- coding: utf-8 -*-
# =====================================================================
#  midi_out.py   MIDI 出力の部品（ステップ2 以降で共通に使う）
#
#  ステップ1で書いた winmm.dll の呼び出しを、ひとつの「クラス」にまとめました。
#  Delphi でいえば、TMidiOut というクラスを独立したユニット（.pas）に
#  切り出したようなものです。他のファイルからは
#      from midi_out import MidiOut
#  と書くだけで使えます（Delphi の uses MidiOut; に相当）。
# =====================================================================

import ctypes

_winmm = ctypes.WinDLL("winmm")


class MidiOut:
    """Windows の MIDI 音源（Microsoft GS Wavetable Synth など）を鳴らすクラス。

    Delphi で書くなら:
        type TMidiOut = class
          private h: HMIDIOUT;
          public constructor Create; procedure NoteOn(...); ...
        end;
    """

    def __init__(self, device=0):
        # __init__ は Delphi の constructor Create にあたります。
        # self は Delphi の Self と同じで、そのオブジェクト自身を指します。
        self.handle = ctypes.c_void_p()
        result = _winmm.midiOutOpen(ctypes.byref(self.handle), device, None, None, 0)
        if result != 0:
            raise RuntimeError(f"MIDI 音源を開けませんでした（エラー番号 {result}）")
        self._warm_up()

    def _warm_up(self):
        # Windows 標準の音源（Microsoft GS Wavetable Synth）は、しばらく使われていないと
        # 最初の1音を準備のあいだに取りこぼすことがあります。
        # そこで開いた直後に、聞こえないほど小さな音（強さ1）を一度だけ鳴らしておきます。
        import time
        self.program(0)
        self._send(0x90, 60, 1)      # ほぼ無音のド
        time.sleep(0.3)
        self._send(0x80, 60, 0)

    def _send(self, status, data1, data2=0):
        # 名前の先頭の _ は「クラスの中だけで使う」という目印（Delphi の private に近い）
        _winmm.midiOutShortMsg(self.handle, status | (data1 << 8) | (data2 << 16))

    def program(self, number, channel=0):
        """音色を変える（0～127、GM 音色番号）"""
        self._send(0xC0 | channel, number)

    def note_on(self, note, velocity=100, channel=0):
        """鍵盤を押す"""
        self._send(0x90 | channel, note, velocity)

    def note_off(self, note, channel=0):
        """鍵盤を離す"""
        self._send(0x80 | channel, note, 0)

    def all_notes_off(self, channel=0):
        """鳴っている音をすべて止める（コントロールチェンジ 123）"""
        self._send(0xB0 | channel, 123, 0)

    def close(self):
        """後片付け（Delphi の destructor Destroy / FormClose での midiOutClose）"""
        if self.handle:
            self.all_notes_off()
            _winmm.midiOutClose(self.handle)
            self.handle = None


# Solfege.exe の音色リストから取り出した GM 音色名（番号 0～127 の順）
# 元のリストのつづり（Marinmba, Bossoon, Emsemble など）はここで直してあります。
GM_NAMES = [
    'AcousticGrandPiano', 'BrightAcousticPiano', 'ElectricGrandPiano', 'Honky-tonkPiano',
    'ElectricPiano1', 'ElectricPiano2', 'Harpsichord', 'Clavi', 'Celesta', 'Glockenspiel',
    'MusicBox', 'Vibraphone', 'Marimba', 'Xylophone', 'TubularBells', 'Dulcimer',
    'DrawbarOrgan', 'PercussiveOrgan', 'RockOrgan', 'ChurchOrgan', 'ReedOrgan', 'Accordion',
    'Harmonica', 'TangoAccordion', 'AcousticGuitar(nylon)', 'AcousticGuitar(steel)',
    'ElectricGuitar(jazz)', 'ElectricGuitar(clean)', 'ElectricGuitar(muted)', 'OverdrivenGuitar',
    'DistortionGuitar', 'GuitarHarmonics', 'AcousticBass', 'ElectricBass(finger)',
    'ElectricBass(pick)', 'FretlessBass', 'SlapBass1', 'SlapBass2', 'SynthBass1', 'SynthBass2',
    'Violin', 'Viola', 'Cello', 'Contrabass', 'TremoloStrings', 'PizzicatoStrings',
    'OrchestralHarp', 'Timpani', 'StringEnsemble1', 'StringEnsemble2', 'SynthStrings1',
    'SynthStrings2', 'ChoirAahs', 'VoiceOohs', 'SynthVoice', 'OrchestraHit', 'Trumpet',
    'Trombone', 'Tuba', 'MutedTrumpet', 'FrenchHorn', 'BrassSection', 'SynthBrass1',
    'SynthBrass2', 'SopranoSax', 'AltoSax', 'TenorSax', 'BaritoneSax', 'Oboe', 'EnglishHorn',
    'Bassoon', 'Clarinet', 'Piccolo', 'Flute', 'Recorder', 'PanFlute', 'BlownBottle',
    'Shakuhachi', 'Whistle', 'Ocarina', 'Lead1(square)', 'Lead2(sawtooth)', 'Lead3(calliope)',
    'Lead4(chiff)', 'Lead5(charang)', 'Lead6(voice)', 'Lead7(fifths)', 'Lead8(bass+lead)',
    'Pad1(newage)', 'Pad2(warm)', 'Pad3(polysynth)', 'Pad4(choir)', 'Pad5(bowed)',
    'Pad6(metallic)', 'Pad7(halo)', 'Pad8(sweep)', 'Fx1(rain)', 'Fx2(soundtrack)',
    'Fx3(crystal)', 'Fx4(atmosphere)', 'Fx5(brightness)', 'Fx6(goblins)', 'Fx7(echoes)',
    'Fx8(sci-fi)', 'Sitar', 'Banjo', 'Shamisen', 'Koto', 'Kalimba', 'Bagpipe', 'Fiddle',
    'Shanai', 'TinkleBell', 'Agogo', 'SteelDrums', 'Woodblock', 'Taiko', 'MelodicTom',
    'SynthDrum', 'ReverseCymbal', 'GuitarFretNoise', 'BreathNoise', 'Seashore', 'BirdTweet',
    'TelephoneRing', 'Helicopter', 'Applause', 'Gunshot',
]
