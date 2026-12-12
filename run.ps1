# Daily run for Windows. Schedule it on weekdays with Task Scheduler (see README).
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force -Path logs | Out-Null
$log = "logs\run-$(Get-Date -Format yyyy-MM).log"
Start-Transcript -Path $log -Append | Out-Null
Write-Output "== $(Get-Date)"

# Optional long-lived Claude login for scheduled runs (CLAUDE_CODE_OAUTH_TOKEN in .env).
if (Test-Path .env) {
  $line = Get-Content .env | Where-Object { $_ -match '^CLAUDE_CODE_OAUTH_TOKEN=' } | Select-Object -First 1
  if ($line) { $env:CLAUDE_CODE_OAUTH_TOKEN = $line.Substring($line.IndexOf('=') + 1) }
}

$py = "python"
git pull --ff-only -q
if ($LASTEXITCODE -ne 0) { Write-Output "git pull failed; continuing with the local copy" }

$status = (& $py tools/card.py status).Trim()
if ($status -eq "SENT") { Write-Output "Already sent today."; Stop-Transcript | Out-Null; exit 0 }

if ($status -eq "NEED_CARD") {
  claude -p "Write today's Network Governance card. Follow CLAUDE.md exactly." `
    --allowedTools "Read,Write,Edit,WebSearch,WebFetch,Bash(python3 tools/card.py *),Bash(python tools/card.py *)" `
    --permission-prompts none
  if ($LASTEXITCODE -ne 0) { Write-Output "Claude run failed"; Stop-Transcript | Out-Null; exit 1 }
}

& $py tools/card.py send
if ($LASTEXITCODE -ne 0) { Stop-Transcript | Out-Null; exit 1 }
git add cards plan.json
git commit -qm "Card $(Get-Date -Format yyyy-MM-dd)"
if ($LASTEXITCODE -eq 0) { git push -q }
Stop-Transcript | Out-Null
