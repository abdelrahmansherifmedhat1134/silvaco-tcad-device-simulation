@echo off
cd /d "%~dp0"
title Optional studies
set DB=C:\sedatools\exe\deckbuild.exe
if not exist "%DB%" (echo DeckBuild not found at %DB% & pause & exit /b)
call :one S4_R5 1 9
call :one S2_HF 2 9
call :one S2_LF 3 9
call :one S5_L100 4 9
call :one S6_L050 5 9
call :one S6_L018 6 9
call :one S6_L013 7 9
call :one S7_T330 8 9
call :one S7_T358 9 9
echo.
echo ALL DONE. You can close this window.
pause
exit /b
:one
if exist %1.out (findstr /c:"finished at" %1.out >nul && (echo [%2/%3] %1 already finished, skipped & exit /b))
echo [%2/%3] %1 started %time:~0,8%
start "" /wait /b "%DB%" -run %1.in -outfile %1.out >nul 2>&1
findstr /c:"finished at" %1.out >nul && (echo        finished %time:~0,8%) || (echo        PROBLEM: see %1.out)
exit /b
