param(
	[string]$NodeVersion = '22.22.3'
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

New-Item -ItemType Directory -Path $runtimeRoot -Force | Out-Null

if (-not (Test-Path $nodeExecutable)) {
	Invoke-WebRequest -Uri $nodeDownloadUrl -OutFile $nodeArchive
	Expand-Archive -LiteralPath $nodeArchive -DestinationPath $runtimeRoot -Force
}

$env:PATH = "$nodeRoot;$env:PATH"

Push-Location $repositoryRoot
try {
	& $nodeExecutable $yarnExecutable `
		workspace '@rocket.chat/meteor' `
		mocha `
		--no-config `
		--require tsx `
		--require ./tests/setup/chaiPlugins.ts `
		tests/unit/server/livechat/lib/requestPdfTranscript.spec.ts `
		tests/unit/server/livechat/api/createRequestPdfTranscriptApiHandler.spec.ts `
		tests/unit/server/livechat/api/transcript.spec.ts

	if ($LASTEXITCODE -ne 0) {
		throw 'The requestPdfTranscript test suite failed.'
	}
} finally {
	Pop-Location
}
