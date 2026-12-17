# Same as shopify-auth.ps1 but with CLI --verbose, and tees everything to
# auth-log.txt so the authorization URL can be inspected.
param(
  [string]$Store     = 'ojasnoor-cuqwacv5.myshopify.com',
  [string]$ScopeFile = 'shopify-scopes-core.txt'
)
$ErrorActionPreference = 'Continue'

$held = Get-NetTCPConnection -LocalPort 13387 -ErrorAction SilentlyContinue
foreach ($conn in $held) {
  $proc = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
  if ($proc -and $proc.ProcessName -eq 'node') {
    Write-Host "Freeing port 13387 (stale node PID $($proc.Id))..."
    Stop-Process -Id $proc.Id -Force -Confirm:$false
    Start-Sleep -Seconds 2
  }
}

$log    = Join-Path $PSScriptRoot 'auth-log.txt'
$path   = Join-Path $PSScriptRoot $ScopeFile
$list   = (Get-Content $path) | Where-Object { $_.Trim() -ne '' }
$scopes = $list -join ','

Write-Host "Store : $Store"
Write-Host "Scopes: $($list.Count)"
Write-Host "Log   : $log"
Write-Host ""

shopify store auth --store $Store --scopes $scopes --verbose 2>&1 | Tee-Object -FilePath $log
