# Authorize the Shopify CLI against the store for `shopify store` commands.
#
# Why this is not just `shopify store auth`: the system default browser here
# is Edge, which is not signed in to the Shopify account. The CLI opens URLs
# by spawning
#   powershell.exe -NoProfile -NonInteractive -EncodedCommand <base64>
# with the URL inside the base64 payload, so we watch for that process and
# decode it. The URL is always written to auth-url.txt.
#
#   .\shopify-auth-chrome.ps1                        # open in Chrome profile
#   .\shopify-auth-chrome.ps1 -OpenIn none           # just capture the URL
#   .\shopify-auth-chrome.ps1 -ScopeFile shopify-scopes.txt   # all 154
#
# Only one attempt can be live at a time: each run mints a fresh state and
# code_challenge bound to this process, and approving an older consent tab
# redirects to a port with nothing listening.
param(
  [string]$Store         = 'ojasnoor-cuqwacv5.myshopify.com',
  [string]$ScopeFile     = 'shopify-scopes-core.txt',
  [string]$ChromeProfile = 'Profile 20',
  [ValidateSet('chrome','none')]
  [string]$OpenIn        = 'chrome'
)
$ErrorActionPreference = 'Continue'

$chrome = $null
if ($OpenIn -eq 'chrome') {
  $chrome = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe"
  ) | Where-Object { Test-Path $_ } | Select-Object -First 1
}

foreach ($conn in (Get-NetTCPConnection -LocalPort 13387 -ErrorAction SilentlyContinue)) {
  $p = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
  if ($p -and $p.ProcessName -eq 'node') {
    Write-Host "Freeing port 13387 (stale node PID $($p.Id))"
    Stop-Process -Id $p.Id -Force -Confirm:$false
    Start-Sleep -Seconds 2
  }
}

$urlFile = Join-Path $PSScriptRoot 'auth-url.txt'
Remove-Item $urlFile -ErrorAction SilentlyContinue

$watcher = Start-Job -ArgumentList $chrome, $ChromeProfile, $urlFile -ScriptBlock {
  param($chrome, $prof, $urlFile)
  $seen = @{}
  $deadline = (Get-Date).AddSeconds(120)
  while ((Get-Date) -lt $deadline) {
    $procs = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" -ErrorAction SilentlyContinue
    foreach ($pr in $procs) {
      if ($seen.ContainsKey($pr.ProcessId)) { continue }
      $seen[$pr.ProcessId] = $true
      if (-not $pr.CommandLine) { continue }
      $m = [regex]::Match($pr.CommandLine, '-EncodedCommand\s+([A-Za-z0-9+/=]+)')
      if (-not $m.Success) { continue }
      try {
        $decoded = [Text.Encoding]::Unicode.GetString([Convert]::FromBase64String($m.Groups[1].Value))
      } catch { continue }
      $u = [regex]::Match($decoded, 'https://[^\s"'']+')
      if ($u.Success -and $u.Value -match 'oauth|code_challenge|myshopify') {
        # No BOM: this file gets read by other tools.
        [IO.File]::WriteAllText($urlFile, $u.Value)
        if ($chrome) {
          Start-Process -FilePath $chrome -ArgumentList "--profile-directory=$prof", $u.Value
        }
        return $u.Value
      }
    }
    Start-Sleep -Milliseconds 100
  }
  return 'TIMEOUT'
}

$list = (Get-Content (Join-Path $PSScriptRoot $ScopeFile)) | Where-Object { $_.Trim() -ne '' }
Write-Host "Store   : $Store"
Write-Host "Scopes  : $($list.Count) from $ScopeFile"
if ($chrome) { Write-Host "Opening : Chrome '$ChromeProfile'" }
else         { Write-Host "Opening : nothing - URL written to auth-url.txt" }
Write-Host ""
Write-Host "Leave THIS window open until it prints a result."
Write-Host ""

shopify store auth --store $Store --scopes ($list -join ',')

Write-Host ""
Write-Host "Exit code: $LASTEXITCODE"
Receive-Job $watcher -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "Watcher: $_" }
Remove-Job $watcher -Force -ErrorAction SilentlyContinue
