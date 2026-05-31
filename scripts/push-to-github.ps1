# Create github.com/nicecog/cama-billive and push (run once after gh auth login).
# Usage: gh auth login   then   .\scripts\push-to-github.ps1

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent

Set-Location $root

gh auth status
if ($LASTEXITCODE -ne 0) {
    Write-Host 'Run: gh auth login'
    exit 1
}

$exists = gh repo view nicecog/cama-billive 2>$null
if ($LASTEXITCODE -ne 0) {
    gh repo create nicecog/cama-billive --public --source=. --remote=origin --description 'Billive API, batch, RN app — Gabia migration'
}

git push -u origin main
Write-Host 'Done: https://github.com/nicecog/cama-billive'
