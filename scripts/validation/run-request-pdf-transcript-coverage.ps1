param(
	[string]$NodeVersion = '22.22.3'
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$nodeRoot = Join-Path $repositoryRoot ".runtime\node-v$NodeVersion-win-x64"
$nodeExecutable = Join-Path $nodeRoot 'node.exe'
$yarnExecutable = Join-Path $repositoryRoot '.yarn\releases\yarn-4.12.0.cjs'

if (-not (Test-Path $nodeExecutable)) {
	throw "Portable Node.js was not found at $nodeExecutable. Run run-request-pdf-transcript-tests.ps1 first."
}

$env:PATH = "$nodeRoot;$env:PATH"

Push-Location $repositoryRoot
try {
	& $nodeExecutable $yarnExecutable `
		workspace '@rocket.chat/meteor' `
		exec nyc `
		--reporter=text `
		--reporter=json-summary `
		--reporter=lcov `
		--check-coverage `
		--lines=80 `
		--statements=80 `
		--functions=80 `
		--branches=80 `
		--include='ee/app/livechat-enterprise/server/api/transcript.ts' `
		--include='ee/app/livechat-enterprise/server/api/requestPdfTranscriptRouteConfig.ts' `
		--include='ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts' `
		--include='ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts' `
		mocha `
		--no-config `
		--require tsx `
		--require ./tests/setup/chaiPlugins.ts `
		tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts `
		tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts `
		tests/unit/server/livechat/api/transcript.spec.ts

	if ($LASTEXITCODE -ne 0) {
		throw 'Coverage measurement failed or did not reach the 80% threshold.'
	}
} finally {
	Pop-Location
}
