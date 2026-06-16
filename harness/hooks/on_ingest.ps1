$ErrorActionPreference = "Stop"

Write-Host "[hook:on_ingest] validating wiki after ingest"
python scripts/validate.py

