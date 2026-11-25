@echo off
REM Worlds of Ultima Traditional Chinese Front-Page Launcher (SE + MD)
setlocal
cd /d "%~dp0.."
where pythonw >nul 2>&1
if %errorlevel%==0 (
    start "" pythonw "%~dp0..\tools\wou_launcher.py" %*
) else (
    python "%~dp0..\tools\wou_launcher.py" %*
)
endlocal
