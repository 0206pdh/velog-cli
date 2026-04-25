$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPath = Join-Path $RepoRoot ".venv"
$VelogHome = Join-Path $env:USERPROFILE ".velog"
$EnvFile = Join-Path $VelogHome ".env"

if (-not (Test-Path $VenvPath)) {
    python -m venv $VenvPath
}

$PythonExe = Join-Path $VenvPath "Scripts\\python.exe"
if (-not (Test-Path $PythonExe)) {
    throw "Virtual environment is incomplete: $PythonExe not found"
}

& $PythonExe -m pip --version *> $null
if ($LASTEXITCODE -ne 0) {
    throw "pip is missing in .venv. Recreate it with: Remove-Item -Recurse -Force .venv; python -m venv .venv"
}

& $PythonExe -m pip install --upgrade pip
& $PythonExe -m pip install -e $RepoRoot

New-Item -ItemType Directory -Force $VelogHome | Out-Null
if (-not (Test-Path $EnvFile)) {
    @"
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
VELOG_ACCESS_TOKEN=
VELOG_USERNAME=
"@ | Set-Content -Encoding UTF8 $EnvFile
}

Write-Output ""
Write-Output "Run with:"
Write-Output "  .\\.venv\\Scripts\\velog.exe --help"
Write-Output ""
Write-Output "Config:"
Write-Output "  $EnvFile"
