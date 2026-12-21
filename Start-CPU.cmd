@echo off
setlocal
cd /d "%~dp0"
call Find.cmd || exit /b 1
set BLENDER_PHYSICS_FAST=1
set BLENDER_CLOTH_CUDA=
set BLENDER_SOFT_CUDA=
set BLENDER_PHYSICS_TRACE=1
"%B%" --factory-startup --disable-autoexec %*
