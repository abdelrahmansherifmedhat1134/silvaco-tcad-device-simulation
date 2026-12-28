@echo off
cd /d "%~dp0"
title Solar cell: two missing runs
set DB=C:\sedatools\exe\deckbuild.exe
if not exist "%DB%" (echo DeckBuild not found at %DB% & pause & exit /b)
if not exist "..\am15g.spec" (echo Missing file: decks\am15g.spec & pause & exit /b)
if not exist "..\si_nk.txt" (echo Missing file: decks\si_nk.txt & pause & exit /b)
call :one run3_with_reflection 1 2
call :one run8_cairo_summer 2 2
echo.
echo Extracted values:
for %%R in (run3_with_reflection run8_cairo_summer) do (
  echo   %%R
  if exist %%R.out findstr /r /c:"^ *Jsc=" /c:"^ *Voc=" /c:"^ *Pmax=" /c:"^ *Eff=" %%R.out
)
echo.
echo ALL DONE. You can close this window.
pause
exit /b
:one
if exist %1.log if exist %1.out (findstr /c:"finished at" %1.out >nul && (echo [%2/%3] %1 already finished, skipped & exit /b))
echo [%2/%3] %1 started %time:~0,8%
start "" /wait /b "%DB%" -run %1.in -outfile %1.out >nul 2>&1
if not exist %1.log (echo        PROBLEM: no result file, see %1.out & exit /b)
findstr /c:"finished at" %1.out >nul && (echo        finished %time:~0,8%) || (echo        PROBLEM: see %1.out)
exit /b
