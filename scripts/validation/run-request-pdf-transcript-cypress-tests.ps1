param(
	[string]$NodeVersion = '22.22.3',
	[string]$RocketChatUrl = 'http://127.0.0.1:3000',
	[switch]$UpdateSnapshots
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$nodeRoot = Join-Path $repositoryRoot ".runtime\node-v$NodeVersion-win-x64"
$npmExecutable = Join-Path $nodeRoot 'npm.cmd'
$cypressRoot = Join-Path $repositoryRoot 'scripts\validation\cypress'
$evidenceDirectory = Join-Path $repositoryRoot 'docs\validation\evidence'
$logPath = Join-Path $evidenceDirectory 'cypress-transcript-validation.log'

if (-not (Test-Path $npmExecutable)) {
	throw "Portable Node.js was not found at $nodeRoot. Run run-request-pdf-transcript-tests.ps1 first."
}

New-Item -ItemType Directory -Path $evidenceDirectory -Force | Out-Null

& (Join-Path $PSScriptRoot 'cleanup-cypress-test-data.ps1')
& (Join-Path $PSScriptRoot 'seed-api-test-admin.ps1') -NodeVersion $NodeVersion
if ($LASTEXITCODE -ne 0) {
	throw 'The Cypress validation administrator could not be prepared.'
}

$health = Invoke-RestMethod -Uri "$RocketChatUrl/api/info" -TimeoutSec 30
if (-not $health.success) {
	throw "Rocket.Chat is not healthy at $RocketChatUrl."
}

$env:PATH = "$nodeRoot;$env:PATH"
$env:CYPRESS_BASE_URL = $RocketChatUrl
$env:UPDATE_CYPRESS_SNAPSHOTS = if ($UpdateSnapshots) { 'true' } else { 'false' }
Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue

Push-Location $cypressRoot
try {
	if (-not (Test-Path (Join-Path $cypressRoot 'node_modules\.bin\cypress.cmd'))) {
		& $npmExecutable install --no-audit --no-fund
		if ($LASTEXITCODE -ne 0) {
			throw 'Cypress dependencies could not be installed.'
		}
	}

	$stdoutPath = Join-Path $evidenceDirectory 'cypress-transcript-validation.stdout.tmp'
	$stderrPath = Join-Path $evidenceDirectory 'cypress-transcript-validation.stderr.tmp'
	$process = Start-Process `
		-FilePath $npmExecutable `
		-ArgumentList @('test', '--', '--headless') `
		-NoNewWindow `
		-Wait `
		-PassThru `
		-RedirectStandardOutput $stdoutPath `
		-RedirectStandardError $stderrPath

	$stdout = if (Test-Path $stdoutPath) { Get-Content -LiteralPath $stdoutPath } else { @() }
	$stderr = if (Test-Path $stderrPath) { Get-Content -LiteralPath $stderrPath } else { @() }
	@($stdout) + @($stderr) | Tee-Object -FilePath $logPath
	Remove-Item -LiteralPath $stdoutPath, $stderrPath -Force -ErrorAction SilentlyContinue

	if ($process.ExitCode -ne 0) {
		throw 'The Cypress transcript validation suite failed.'
	}
} finally {
	Pop-Location
	& (Join-Path $PSScriptRoot 'cleanup-cypress-test-data.ps1')
}
