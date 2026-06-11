param(
	[string]$NodeVersion = '22.22.3',
	[string]$RocketChatUrl = 'http://localhost:3000'
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$nodeRoot = Join-Path $repositoryRoot ".runtime\node-v$NodeVersion-win-x64"
$nodeExecutable = Join-Path $nodeRoot 'node.exe'
$runtimeRoot = Join-Path $repositoryRoot '.runtime\stagehand'
$stagehandPackage = Join-Path $runtimeRoot 'node_modules\@browserbasehq\stagehand\package.json'
$scriptPath = Join-Path $PSScriptRoot 'stagehand\request-pdf-transcript.stagehand.mjs'
$evidenceDirectory = Join-Path $repositoryRoot 'docs\validation\evidence'
$logPath = Join-Path $evidenceDirectory 'stagehand-transcript-validation.log'

if (-not (Test-Path $nodeExecutable)) {
	throw "Portable Node.js was not found at $nodeExecutable. Run run-request-pdf-transcript-tests.ps1 first."
}

try {
	Invoke-RestMethod -Uri 'http://localhost:11434/api/tags' -TimeoutSec 10 | Out-Null
} catch {
	throw 'Ollama is not available at http://localhost:11434.'
}

New-Item -ItemType Directory -Path $runtimeRoot,$evidenceDirectory -Force | Out-Null

if (-not (Test-Path $stagehandPackage)) {
	& npm install --prefix $runtimeRoot '@browserbasehq/stagehand@3.5.0' 'zod@3'
	if ($LASTEXITCODE -ne 0) {
		throw 'Stagehand dependencies could not be installed.'
	}
}

$env:ROCKETCHAT_URL = $RocketChatUrl
$env:VALIDATION_EVIDENCE_DIR = $evidenceDirectory

$nativeErrorPreference = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
& $nodeExecutable $scriptPath 2>&1 | Tee-Object -FilePath $logPath
$stagehandExitCode = $LASTEXITCODE
$ErrorActionPreference = $nativeErrorPreference

if ($stagehandExitCode -ne 0) {
	throw 'The Stagehand transcript validation failed.'
}
