param([switch]$Install, [switch]$Build)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot)
function Invoke-Checked([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program $Arguments failed" }
}
$python = ".\.venv\Scripts\python.exe"
if ($Install) {
    if (!(Test-Path $python)) { Invoke-Checked python @("-m","venv",".venv") }
    Invoke-Checked $python @("-m","pip","install","-e",".[production]")
    Invoke-Checked npm.cmd @("ci")
}
Invoke-Checked docker @("compose","up","-d","--build","--wait")
Invoke-Checked docker @("compose","exec","-T","postgres","psql","-U","toonnova","-c","SELECT 1")
Invoke-Checked docker @("compose","exec","-T","redis","redis-cli","ping")
Invoke-Checked $python @("-m","pip","check")
Invoke-Checked $python @("-m","pytest")
foreach ($task in "type-check","lint") { Invoke-Checked npm.cmd @("run",$task) }
if ($Build) { Invoke-Checked npm.cmd @("run","build") }
if (!(Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue)) {
    Start-Process -WindowStyle Hidden -FilePath npm.cmd -ArgumentList "run start --workspace apps/dashboard -- --hostname 127.0.0.1"
    Start-Sleep 5
}
if ((Invoke-RestMethod http://127.0.0.1:8000/api/health).status -ne "ok") { throw "API failed" }
if ((Invoke-WebRequest http://127.0.0.1:3000 -UseBasicParsing).Content -notmatch "ToonNova") { throw "Dashboard failed" }
$services = Invoke-RestMethod http://127.0.0.1:8000/api/services
$services
if (!$services.database -or !$services.redis -or !$services.worker) { throw "Service unavailable" }
for ($i=0; $i -lt 20; $i++) {
    if ((docker compose exec -T redis redis-cli GET toonnova:beat:alive) -eq "1") { return }
    Start-Sleep 2
}
throw "No Beat heartbeat"
