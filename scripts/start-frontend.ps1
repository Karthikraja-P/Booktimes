param([string]$ApiBaseUrl = '')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location (Join-Path $projectRoot 'frontend')
try {
    if (-not (Test-Path -LiteralPath 'node_modules')) {
        npm ci
        if ($LASTEXITCODE -ne 0) { throw 'Frontend dependency installation failed.' }
    }
    # An explicit operator argument takes precedence over environment defaults.
    if ($ApiBaseUrl) {
        $env:INTERNAL_API_URL = $ApiBaseUrl.TrimEnd('/')
    } elseif (-not $env:INTERNAL_API_URL -and -not (Test-Path -LiteralPath '.env.local')) {
        $env:INTERNAL_API_URL = 'http://127.0.0.1:8001'
    }
    npm run dev -- --hostname 127.0.0.1
    if ($LASTEXITCODE -ne 0) { throw 'Frontend failed to start.' }
} finally {
    Pop-Location
}
