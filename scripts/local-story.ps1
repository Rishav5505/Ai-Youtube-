param([Parameter(Mandatory=$true)][ValidatePattern('^[a-z0-9-]{1,50}$')][string]$Key)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_NO_CLOUD = '1'
$env:OLLAMA_MODELS = "$PWD\data\models"
$env:OLLAMA_NUM_PARALLEL = '1'
$env:OLLAMA_MAX_LOADED_MODELS = '1'
$env:APP_DEBUG = 'false'
$exe = "$PWD\data\tools\ollama\ollama.exe"
if (!(Test-Path $exe)) {throw 'Install the portable Windows Ollama release in data/tools/ollama'}
try { Invoke-RestMethod http://127.0.0.1:11434/api/version -TimeoutSec 3 | Out-Null }
catch {
    Start-Process -WindowStyle Hidden -FilePath $exe -ArgumentList 'serve' -RedirectStandardError "$PWD\ollama-server.log"
    Start-Sleep 4
}
$tags = Invoke-RestMethod http://127.0.0.1:11434/api/tags
if ($tags.models.name -notcontains 'qwen2.5:1.5b') {throw 'Missing local qwen2.5:1.5b. No cloud fallback.'}
& .venv/Scripts/python.exe -m packages.local_story $Key
if ($LASTEXITCODE) {throw 'Story planning failed'}
