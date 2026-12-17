# Authorize the Shopify CLI against the store for `shopify store` commands.
#
#   .\shopify-auth.ps1                              # 107 grantable scopes
#   .\shopify-auth.ps1 -ScopeFile shopify-scopes.txt # all 154 (incl. restricted)
#
# Re-run this if the stored token expires or lacks a scope you need.
param(
  [string]$Store     = 'ojasnoor-cuqwacv5.myshopify.com',
  [string]$ScopeFile = 'shopify-scopes-core.txt'
)

$ErrorActionPreference = 'Continue'

# The CLI listens on 13387 for the OAuth callback. A previous run that was
# interrupted can leave the port held, which fails the next attempt.
$held = Get-NetTCPConnection -LocalPort 13387 -ErrorAction SilentlyContinue
foreach ($conn in $held) {
  $proc = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
  if ($proc -and $proc.ProcessName -eq 'node') {
    Write-Host "Freeing port 13387 (stale node PID $($proc.Id))..."
    Stop-Process -Id $proc.Id -Force -Confirm:$false
    Start-Sleep -Seconds 2
  }
}

$path   = Join-Path $PSScriptRoot $ScopeFile
$list   = (Get-Content $path) | Where-Object { $_.Trim() -ne '' }
$scopes = $list -join ','

Write-Host ""
Write-Host "Store  : $Store"
Write-Host "Scopes : $($list.Count) from $ScopeFile"
Write-Host ""
Write-Host "Your browser will open an 'Install app' page for the store."
Write-Host "Click Install / Update to finish. This window will then print the token info."
Write-Host ""

shopify store auth --store $Store --scopes $scopes

Write-Host ""
Write-Host "Exit code: $LASTEXITCODE"
