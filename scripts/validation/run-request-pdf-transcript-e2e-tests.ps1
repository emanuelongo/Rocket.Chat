param(
	[string]$NodeVersion = '22.22.3',
	[string]$RocketChatUrl = 'http://localhost:3000'
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$runtimeRoot = Join-Path $repositoryRoot '.runtime'
$nodeArchiveName = "node-v$NodeVersion-win-x64"
$nodeRoot = Join-Path $runtimeRoot $nodeArchiveName
$nodeExecutable = Join-Path $nodeRoot 'node.exe'
$nodeArchive = Join-Path $runtimeRoot "$nodeArchiveName.zip"
$nodeDownloadUrl = "https://nodejs.org/dist/v$NodeVersion/$nodeArchiveName.zip"
$yarnExecutable = Join-Path $repositoryRoot '.yarn\releases\yarn-4.12.0.cjs'
$evidenceDirectory = Join-Path $repositoryRoot 'docs\validation\evidence'
$logPath = Join-Path $evidenceDirectory 'request-pdf-transcript-e2e.log'

New-Item -ItemType Directory -Path $runtimeRoot,$evidenceDirectory -Force | Out-Null

if (-not (Test-Path $nodeExecutable)) {
	Invoke-WebRequest -Uri $nodeDownloadUrl -OutFile $nodeArchive
	Expand-Archive -LiteralPath $nodeArchive -DestinationPath $runtimeRoot -Force
}

$env:PATH = "$nodeRoot;$env:PATH"
$env:TEST_API_URL = $RocketChatUrl

try {
	Invoke-WebRequest `
		-Method Post `
		-Uri "$RocketChatUrl/api/v1/omnichannel/unknown/request-transcript" `
		-UseBasicParsing `
		-TimeoutSec 15 | Out-Null
} catch {
	$response = $_.Exception.Response
	if ($response) {
		$reader = [IO.StreamReader]::new($response.GetResponseStream())
		$body = $reader.ReadToEnd()
		if ($body -match 'enterprise feature' -and $body -match 'error-action-not-allowed') {
			throw @'
The Rocket.Chat Enterprise license is not active in the current Docker database.
Reactivate the license at http://localhost:3000 before running the six E2E transcript scenarios.
Unit tests, coverage, Jenkins and SonarQube do not require this license.
'@
		}
	}
}

& (Join-Path $PSScriptRoot 'seed-api-test-admin.ps1') -NodeVersion $NodeVersion

Push-Location $repositoryRoot
try {
	& $nodeExecutable $yarnExecutable `
		workspace '@rocket.chat/meteor' `
		mocha `
		--no-config `
		--require tsx `
		--require ./tests/setup/chaiPlugins.ts `
		--timeout 60000 `
		tests/end-to-end/api/livechat/request-pdf-transcript.validation.spec.ts 2>&1 |
		Tee-Object -FilePath $logPath

	if ($LASTEXITCODE -ne 0) {
		throw 'The requestPdfTranscript E2E test suite failed.'
	}
} finally {
	Pop-Location
}
