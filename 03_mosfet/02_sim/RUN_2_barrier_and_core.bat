@echo off
cd /d "%~dp0"
title Barrier plot and core standouts
set DB=C:\sedatools\exe\deckbuild.exe
if not exist "%DB%" (echo DeckBuild not found at %DB% & pause & exit /b)
call :one E2 1 7
call :one S4_R1 2 7
call :one S4_R2 3 7
call :one S4_R3 4 7
call :one S4_R4 5 7
call :one S3 6 7
call :one S1 7 7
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
