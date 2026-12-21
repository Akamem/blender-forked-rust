@echo off
setlocal
cd /d "%~dp0"
call Find.cmd || exit /b 1
if not exist results\verified.txt (echo Test-Blender.cmd must pass CUDA verification first. & pause & exit /b 1)
set BLENDER_PHYSICS_FAST=1
set BLENDER_CLOTH_CUDA=on
set BLENDER_SOFT_CUDA=on
set BLENDER_PHYSICS_TRACE=1
"%B%" --factory-startup --disable-autoexec %*
