# CareStack — Local Workstation Tool Check (Windows PowerShell)
Write-Host "=== CareStack Local Environment Check ===" -ForegroundColor Cyan

$required = @("git", "docker", "kubectl", "python", "wsl")
$optional = @("terraform", "kind", "helm", "gh", "aws")

Write-Host "`n[Required for Local Build]" -ForegroundColor Yellow
foreach ($tool in $required) {
    $cmd = Get-Command $tool -ErrorAction SilentlyContinue
    if ($cmd) {
        Write-Host "  [OK]      $tool -> $($cmd.Source)" -ForegroundColor Green
    } else {
        Write-Host "  [MISSING] $tool" -ForegroundColor Red
    }
}

Write-Host "`n[Optional / Later Phases]" -ForegroundColor Yellow
foreach ($tool in $optional) {
    $cmd = Get-Command $tool -ErrorAction SilentlyContinue
    if ($cmd) {
        Write-Host "  [OK]      $tool -> $($cmd.Source)" -ForegroundColor Green
    } else {
        Write-Host "  [LATER]   $tool (install when needed)" -ForegroundColor DarkGray
    }
}

Write-Host "`nTip: Ensure Docker Desktop is running before starting 'docker compose up --build'." -ForegroundColor Cyan
