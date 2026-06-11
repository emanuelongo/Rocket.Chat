param(
	[string]$NodeVersion = '22.22.3',
	[string]$RocketChatUrl = 'http://localhost:3000'
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$nodeRoot = Join-Path $repositoryRoot ".runtime\node-v$NodeVersion-win-x64"
$nodeExecutable = Join-Path $nodeRoot 'node.exe'
$yarnExecutable = Join-Path $repositoryRoot '.yarn\releases\yarn-4.12.0.cjs'
$evidenceDirectory = Join-Path $repositoryRoot 'docs\validation\evidence'
$logPath = Join-Path $evidenceDirectory 'request-pdf-transcript-nonfunctional.log'

if (-not (Test-Path $nodeExecutable)) {
	throw "Portable Node.js was not found at $nodeExecutable. Run run-request-pdf-transcript-tests.ps1 first."
}

$env:PATH = "$nodeRoot;$env:PATH"
$env:TEST_API_URL = $RocketChatUrl
$env:VALIDATION_EVIDENCE_DIR = $evidenceDirectory

New-Item -ItemType Directory -Path $evidenceDirectory -Force | Out-Null

& (Join-Path $PSScriptRoot 'seed-api-test-admin.ps1') -NodeVersion $NodeVersion

Push-Location $repositoryRoot
try {
	& $nodeExecutable $yarnExecutable `
		workspace '@rocket.chat/meteor' `
		mocha `
		--no-config `
		--require tsx `
		--require ./tests/setup/chaiPlugins.ts `
		--timeout 120000 `
		tests/end-to-end/api/livechat/request-pdf-transcript.nonfunctional.spec.ts 2>&1 |
		Tee-Object -FilePath $logPath

	if ($LASTEXITCODE -ne 0) {
		throw 'The requestPdfTranscript security or performance suite failed.'
	}
} finally {
	Pop-Location
}
