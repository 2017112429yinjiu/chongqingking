@echo off
setlocal
set "store_engine=%~dp0..\tools\godot-4.6.3"
"%store_engine%\Godot_v4.6.3-stable_win64_console.exe" --headless --path "%~dp0game" --import
if errorlevel 1 exit /b 1
"%store_engine%\Godot_v4.6.3-stable_win64.exe" --path "%~dp0game" res://walk.tscn %*
exit /b %errorlevel%
