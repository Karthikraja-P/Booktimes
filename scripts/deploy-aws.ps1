param(
    [string]$Region = 'ap-south-1',
    [string]$StackName = 'booktimes-backend-dev',
    [string]$AppOrigin = 'http://localhost:3001',
    [string]$ExistingTableName = '',
    [string]$ExistingBucketName = ''
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
if (-not (Get-Command sam -ErrorAction SilentlyContinue)) { throw 'Install the AWS SAM CLI before deployment.' }
if (-not (Get-Command aws -ErrorAction SilentlyContinue)) { throw 'Install and authenticate the AWS CLI before deployment.' }
$secureCookies = if ($AppOrigin.StartsWith('https://')) { 'true' } else { 'false' }
if ($secureCookies -eq 'false' -and $AppOrigin -notin @('http://localhost:3001', 'http://127.0.0.1:3001')) {
    throw 'Use HTTPS for a remotely hosted frontend.'
}
Push-Location $projectRoot
try {
    aws sts get-caller-identity --query Account --output text
    if ($LASTEXITCODE -ne 0) { throw 'AWS authentication is unavailable.' }
    sam validate --lint --template-file infra/aws/template.json --region $Region
    if ($LASTEXITCODE -ne 0) { throw 'AWS template validation failed.' }
    sam build --template-file infra/aws/template.json
    if ($LASTEXITCODE -ne 0) { throw 'AWS Lambda packaging failed. Python 3.13 must be installed.' }
    $overrides = @("AppOrigin=$AppOrigin", "SecureCookies=$secureCookies")
    if ($ExistingTableName) { $overrides += "ExistingTableName=$ExistingTableName" }
    if ($ExistingBucketName) { $overrides += "ExistingBucketName=$ExistingBucketName" }
    sam deploy --stack-name $StackName --region $Region --resolve-s3 --capabilities CAPABILITY_IAM --parameter-overrides $overrides --no-fail-on-empty-changeset
    if ($LASTEXITCODE -ne 0) { throw 'Deployment failed; inspect the CloudFormation stack events.' }
    $apiUrl = aws cloudformation describe-stacks --stack-name $StackName --region $Region --query "Stacks[0].Outputs[?OutputKey=='ApiBaseUrl'].OutputValue | [0]" --output text
    if ($LASTEXITCODE -ne 0 -or -not $apiUrl.StartsWith('https://')) { throw 'The deployed API URL could not be retrieved.' }
    Write-Host "Booktimes backend: $apiUrl"
    Write-Host "Set INTERNAL_API_URL=$apiUrl in frontend/.env.local and restart the frontend."
    Invoke-RestMethod -Uri "$apiUrl/api/health"
} finally {
    Pop-Location
}
