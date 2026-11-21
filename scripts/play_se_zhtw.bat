@echo off
setlocal
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0play_wou_zhtw.ps1" -Game se %*
if errorlevel 1 pause
