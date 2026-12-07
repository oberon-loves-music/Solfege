@echo off
rem ============================================================
rem  build_exe.bat   Easy Solfege の exe を作る
rem  このファイルをダブルクリックすると、dist\EasySolfege.exe ができます。
rem  （PyInstaller という道具をインストールして使います）
rem ============================================================
chcp 65001 > nul
cd /d "%~dp0"

set PY=python
where py > nul 2> nul && set PY=py

echo [1/2] PyInstaller を準備しています...
%PY% -m pip install --upgrade pyinstaller
if errorlevel 1 goto error

echo [2/2] EasySolfege.exe を作っています（1～2分かかります）...
%PY% -m PyInstaller --noconfirm --onefile --windowed --name EasySolfege --add-data "solfegehelp.txt;." --add-data "solfegehelp_en.txt;." Solfege.pyw
if errorlevel 1 goto error

echo.
echo 完成しました： %~dp0dist\EasySolfege.exe
pause
exit /b 0

:error
echo.
echo うまくいきませんでした。上に出ているメッセージを確認してください。
pause
exit /b 1
