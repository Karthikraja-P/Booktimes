$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$backendPath = Join-Path $projectRoot 'backend'
$pythonPath = Join-Path $backendPath '.venv\Scripts\python.exe'
Push-Location $backendPath
try {
    if (-not (Test-Path -LiteralPath $pythonPath)) {
        py -3 -m venv .venv
        if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.12+ to create the backend environment.' }
    }
    & $pythonPath -m pip install -r requirements-dev.txt
    if ($LASTEXITCODE -ne 0) { throw 'Backend dependency installation failed.' }
    if (-not $env:APP_ORIGIN) { $env:APP_ORIGIN = 'http://localhost:3000' }
    & $pythonPath -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
    if ($LASTEXITCODE -ne 0) { throw 'Backend failed to start.' }
} finally {
    Pop-Location
}
