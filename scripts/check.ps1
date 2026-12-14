uv run python -m pytest -q
if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: tests"; exit 1 }

uv run python scripts/export_openapi.py --check
if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: openapi"; exit 1 }

Write-Host "all good"