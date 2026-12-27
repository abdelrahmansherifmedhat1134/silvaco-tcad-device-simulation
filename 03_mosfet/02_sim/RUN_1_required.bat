@echo off
cd /d "%~dp0"
title Gates 1 to 3, required curves
set DB=C:\sedatools\exe\deckbuild.exe
if not exist "%DB%" (echo DeckBuild not found at %DB% & pause & exit /b)
call :one A0 1 11
call :one A1_L100_coarse 2 11
call :one A1_L100_fine 3 11
call :one A1_L010_coarse 4 11
call :one A1_L010_fine 5 11
call :one B1_B2 6 11
call :one C1_L100 7 11
call :one C2 8 11
call :one D1 9 11
call :one E1_L025 10 11
call :one E1_L010 11 11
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
