$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot)
$python = ".\.venv\Scripts\python.exe"
& $python -c "from apps.worker.main import render_video; result=render_video.delay('moon-lantern').get(timeout=300); print(result); assert 'preview.mp4' in result"
if ($LASTEXITCODE -ne 0) { throw "Mock rendering failed or worker busy" }
& $python scripts/smoke.py
if ($LASTEXITCODE -ne 0) { throw "Demo verification failed" }
