@echo off
setlocal
cd /d "%~dp0"
"Godot_v4.6.3-stable_win64.exe" --headless --audio-driver Dummy --max-fps 60 --main-pack "ShanchengServer.pck" --log-file "server.log" -- --serve
exit /b %errorlevel%
