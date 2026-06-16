$ErrorActionPreference = "Stop"

$Root = Resolve-Path (Join-Path $PSScriptRoot "..")
$Dist = Join-Path $Root "dist"
$Zip = Join-Path $Dist "final_wiki_harness_source.zip"

if (!(Test-Path $Dist)) {
    New-Item -ItemType Directory -Path $Dist | Out-Null
}

if (Test-Path $Zip) {
    Remove-Item -LiteralPath $Zip
}

Get-ChildItem -Path $Root -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force

$Paths = @(
    "AGENTS.md",
    "RULES.md",
    "README.md",
    "CHECKLIST.md",
    "PUBLISHING.md",
    "SUBMISSION_TEMPLATE.md",
    ".gitignore",
    "manifest.json",
    "raw",
    "wiki",
    "tools",
    "harness",
    "scripts",
    "demo"
) | ForEach-Object { Join-Path $Root $_ }

Compress-Archive -Path $Paths -DestinationPath $Zip
Write-Host "Created $Zip"
