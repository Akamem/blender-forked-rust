@echo off
setlocal
cd /d "%~dp0"
call Find.cmd || goto failed
if not exist results mkdir results
if exist results\verified.txt del results\verified.txt
set BLENDER_CLOTH_CUDA=
set BLENDER_SOFT_CUDA=
set BLENDER_PHYSICS_TRACE=1
set BLENDER_PHYSICS_FAST=0
"%B%" -b --factory-startup --disable-autoexec -t 8 --python-exit-code 1 -P scene_test.py -- results\reference.npz >results\reference.log 2>&1 || goto failed
set BLENDER_PHYSICS_FAST=1
"%B%" -b --factory-startup --disable-autoexec -t 8 --python-exit-code 1 -P native_test.py -- results\live_cpu.npz >results\live_cpu.log 2>&1 || goto failed
"%B%" -b --factory-startup --disable-autoexec -t 8 --python-exit-code 1 -P scene_test.py -- results\cpu.npz results\reference.npz >results\cpu.log 2>&1 || goto failed
findstr /c:"Soft Body grid active" results\cpu.log || goto failed
findstr /c:"Cloth rows active" results\cpu.log || goto failed
echo CPU comparison passed. See results\cpu.json and results\reference.json.
set BLENDER_CLOTH_CUDA=verify
set BLENDER_SOFT_CUDA=verify
"%B%" -b --factory-startup --disable-autoexec -t 8 --python-exit-code 1 -P native_test.py -- results\live_gpu.npz >results\live_gpu.log 2>&1 || goto fallback
"%B%" -b --factory-startup --disable-autoexec -t 8 --python-exit-code 1 -P scene_test.py -- results\gpu.npz results\reference.npz >results\gpu.log 2>&1 || goto failed
findstr /c:"CUDA mismatch" /c:"CUDA operation failed" /c:"CUDA unavailable" results\gpu.log && goto fallback
findstr /c:"CUDA nonzero product matched" results\gpu.log || goto fallback
findstr /c:"Soft CUDA neighbors matched" results\gpu.log || goto fallback
findstr /c:"Soft CUDA unavailable" results\gpu.log && goto fallback
echo CUDA verification passed for this scene. The verification timings include CPU work.
echo verified>results\verified.txt
pause
exit /b 0
:fallback
echo CUDA unavailable or failed verification. Use Start-CPU.cmd and inspect results\gpu.log.
pause
exit /b 2
:failed
echo Comparison failed. Inspect the log files under results before using this build.
pause
exit /b 1
