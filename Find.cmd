@echo off
set "B=%~dp0blender.exe"
if not exist "%B%" exit /b 1
exit /b 0
