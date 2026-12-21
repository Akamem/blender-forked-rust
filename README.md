# Blender 5.0 Windows physics experiment

This branch builds Blender 5.0.0 from source with Physics.patch on a Windows runner. The workflow checks both native solvers together and separately checks the added Live Physics modifier. No character files are used.

When a run passes, extract its Windows artifact completely. Run Test-Blender.cmd on the NVIDIA PC before Start-CUDA.cmd. Start-CPU.cmd launches the CPU comparison. Keep original scenes backed up and use Save As for testing.

GPU coverage is partial. Cloth accelerates selected matrix operations. Soft Body accelerates eligible self-collision searches only when self-collision is enabled. Verification on a CPU runner cannot establish GPU performance.
