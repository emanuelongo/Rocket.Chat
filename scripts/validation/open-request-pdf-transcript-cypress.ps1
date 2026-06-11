param(
	[string]$NodeVersion = '22.22.3',
	[string]$RocketChatUrl = 'http://127.0.0.1:3000',
	[ValidateSet('electron', 'chrome', 'edge')]
	[string]$Browser = 'electron'
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$nodeRoot = Join-Path $repositoryRoot ".runtime\node-v$NodeVersion-win-x64"
$npmExecutable = Join-Path $nodeRoot 'npm.cmd'
$cypressRoot = Join-Path $repositoryRoot 'scripts\validation\cypress'
$cypressExecutable = Join-Path $cypressRoot 'node_modules\.bin\cypress.cmd'

if (-not (Test-Path $npmExecutable)) {
	throw "Portable Node.js was not found at '$nodeRoot'."
}

try {
	$health = Invoke-RestMethod -Uri "$RocketChatUrl/api/info" -TimeoutSec 30
} catch {
	throw "Rocket.Chat is not available at '$RocketChatUrl'. Start it with '.\scripts\validation\start-rocketchat.ps1 -TestMode'."
}

if (-not $health.version) {
	throw "Rocket.Chat returned an invalid health response at '$RocketChatUrl'."
}

& (Join-Path $PSScriptRoot 'cleanup-cypress-test-data.ps1')
& (Join-Path $PSScriptRoot 'seed-api-test-admin.ps1') -NodeVersion $NodeVersion
if ($LASTEXITCODE -ne 0) {
	throw 'The Cypress validation administrator could not be prepared.'
}

if (-not (Test-Path $cypressExecutable)) {
	Push-Location $cypressRoot
	try {
		& $npmExecutable install --no-audit --no-fund
		if ($LASTEXITCODE -ne 0) {
			throw 'Cypress dependencies could not be installed.'
		}
	} finally {
		Pop-Location
	}
}

$env:PATH = "$nodeRoot;$env:PATH"
$env:CYPRESS_BASE_URL = $RocketChatUrl
Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue

Write-Host "Opening Cypress against Rocket.Chat $($health.version) at $RocketChatUrl."
Write-Host 'Expected specs: request-pdf-transcript.feature, transcript-api, transcript-security-performance and transcript-ui-accessibility-regression.'

Start-Process `
	-FilePath $cypressExecutable `
	-ArgumentList @('open', '--e2e', '--browser', $Browser) `
	-WorkingDirectory $cypressRoot
