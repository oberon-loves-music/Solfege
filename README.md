# Easy Solfege — ear training and sight-singing for late starters

*Japanese version: [README_ja.md](README_ja.md)*

**Easy Solfege** is a small program for learning to recognize notes by ear.
It plays short sequences of notes through the computer's built-in MIDI synthesizer;
you listen, play back what you heard on an on-screen keyboard, and see the result
on a five-line staff.

It comes in two forms:

- **Browser version — try it now:** **[https://oberon-loves-music.github.io/Solfege/](https://oberon-loves-music.github.io/Solfege/)**
  Works on phones, tablets and computers with no installation. It also has a
  **sight-singing** mode: read a short melody, sing it, and the app listens through the
  microphone and tells you which notes were in tune, within a tolerance you choose.
  On a phone you can add it to your home screen and use it like an app.
- **Windows version** — the Python program in this repository (ear training).

*Easy Solfege is not related to GNU Solfege, a different ear-training program.*

## Why this program exists

I am an amateur musician who started playing an instrument late in life.
I grew up without music around me and never had formal music training,
so ear training — hearing a note and naming it, and reading a score and singing it —
has always been a struggle.

I have no wish to chase perfect pitch. But I have always admired, and honestly envied,
people who can hear a beautiful melody, remember it at once, and write it down or play it.
I wanted to be able to catch notes at the speed of real music.
After trying many methods with little success, I wrote this program in 2002
as an easy practice tool that I could actually keep using.

In 2026 I rewrote it in Python and renamed it Easy Solfege, adding a staff display, key selection
and a tonic reference tone — features I could only dream of back then.
I also made a browser version with sight-singing practice using the microphone.

## The idea behind it

- **Start small.** Hearing every note at once is too hard for a beginner and only causes confusion.
  Start with just Do–Re–Mi. When you can tell them apart reliably, add Fa.
  When the white keys are solid, add the black keys one at a time.
- **No scores, no percentages.** Each note is simply marked right or wrong.
  Your ears are the judge; practice at your own pace, as long as you like.
  That is the secret of keeping at it.
- **Easy review.** Replay the same question as often as you want, even halfway through answering,
  and change the tempo freely.
- **Choose your sound.** Any of the 128 General MIDI instruments can be used.
  You can even let the notes play softly in the background, like ambient music,
  so your ears get used to them naturally.

## Features (Windows version)

- On-screen keyboard (A3–G6, shiftable by octaves). Left-click plays a note;
  right-click chooses whether that key is used in questions (selected keys are marked with a dot).
- Questions of 1–8 notes, tempo 10–180, optional rests between notes.
- Answers can be entered with the mouse or the computer keyboard; each note is marked ● (right) or × (wrong).
- **Staff display**: the question (left) and your answer (right) are written on separate staves,
  each of which can be shown or hidden. Correct answers are green, wrong ones red.
- **24 keys**: choosing a key selects its scale and adds the key signature to the staves.
  Notes are spelled correctly for the key (for example, C♭ in E♭ minor).
- **Tonic reference**: play the tonic on demand, or automatically before each question —
  useful for practicing relative pitch.
- **Clef follows the instrument**: bass clef for cello, double bass, bassoon, etc.,
  alto clef for viola, treble clef for most others, automatic for piano.
- **"Keep playing" mode** for relaxed, ambient-style listening.
- **Japanese / English** interface, switchable from the *Language* menu.
  Note names are shown as C D E in English and ド レ ミ in Japanese.

## Keyboard shortcuts

| Key | Action |
|---|---|
| N / F2 | Next question |
| R / F4 | Repeat the question (clears your answer so you can try again) |
| C | Play the tonic |
| M | Show / hide the question |
| I | Answer input on / off |
| F1 | Help |
| A S D F G H J K L ; | White keys (C4–E5) |
| W E T Y U O P | Black keys |

Use half-width (direct) input mode when playing with the computer keyboard.

## Suggested ways to use it

1. **For string or wind players and singers** — practicing "hear a pitch, then produce it accurately
   without looking at the score": pick 3–5 notes, slow tempo, turn on rests,
   and sing or play each note back right after you hear it.
2. **Ambient listening** — choose a soft sound such as *Pad 2 (warm)* or *FX 3 (crystal)*,
   a slow tempo, a few notes, and press *Keep playing*. Let it run quietly while you do other things.
3. **Composition by chance** (half joking) — record the output while changing notes,
   tempo and sound as you like. Surprisingly interesting music can come out of it.

## Download and run

- **Easiest:** download `EasySolfege.exe` from the [Releases](../../releases) page and double-click it.
  No installation is needed.
- **From source:** install [Python](https://www.python.org/) 3 for Windows, then double-click `Solfege.pyw`
  (or run `python solfege_app.py`). No extra packages are required.

**If Windows shows "Windows protected your PC":** this blue warning (Microsoft Defender SmartScreen)
often appears the first time you open a program downloaded from the internet that has no paid
code-signing certificate, as is usual for small hobby programs. Click **More info**, then **Run anyway**.
If you prefer, you can read the source code here and run it with Python instead, or build the exe yourself.

Requirements: Windows 10 or 11. Sound is produced by Windows' built-in MIDI synthesizer
(Microsoft GS Wavetable Synth) through `winmm.dll`.

## Building the exe yourself

Double-click `build_exe.bat`. It installs [PyInstaller](https://pyinstaller.org/) and creates
`dist\EasySolfege.exe` with the help files included.

## Files

| File | Contents |
|---|---|
| `Solfege.pyw` | Launcher (double-click to start without a console window) |
| `solfege_app.py` | Main program: questions, answers, staff, keys, tonic |
| `keyboard_window.py` | The on-screen keyboard window |
| `midi_out.py` | MIDI output via Windows `winmm.dll` (same API the 2002 Delphi version used) |
| `i18n.py` | All on-screen text in Japanese and English (add a language here) |
| `solfegehelp.txt`, `solfegehelp_en.txt` | Help text (Japanese, English) |
| `examples/midi_hello.py` | A tiny first step: plays a C major scale, with comments comparing Python and Delphi |
| `build_exe.bat` | Builds `EasySolfege.exe` with PyInstaller |
| `docs/` | The browser version (published with GitHub Pages) |

The source code is commented in Japanese, often comparing Python with Delphi/Pascal,
since this rewrite was also my way of learning Python.

## Adding a language

All on-screen text is collected in `i18n.py`. To add a language, add an entry to `LANGUAGES`
and a matching dictionary to `TEXTS`, and (optionally) a translated help file. Contributions are welcome.

## Credits

- Original: *Solfege* (2002, Delphi) by Y. Katayama
- Python and browser versions: 2026, Y. Katayama.
  Developed with the assistance of Anthropic's AI, Claude.

## License

[MIT License](LICENSE) — Copyright (c) 2002, 2026 Y. Katayama
