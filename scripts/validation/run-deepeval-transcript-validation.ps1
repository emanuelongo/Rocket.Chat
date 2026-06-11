param(
	[string]$DeepEvalVersion = '4.0.5'
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$venvRoot = Join-Path $repositoryRoot '.runtime\deepeval-venv'
$pythonExecutable = Join-Path $venvRoot 'Scripts\python.exe'
$scriptPath = Join-Path $PSScriptRoot 'deepeval\test_transcript_quality.py'
$evidenceDirectory = Join-Path $repositoryRoot 'docs\validation\evidence'
$logPath = Join-Path $evidenceDirectory 'deepeval-transcript-quality.log'

try {
	Invoke-RestMethod -Uri 'http://localhost:11434/api/tags' -TimeoutSec 10 | Out-Null
} catch {
	throw 'Ollama is not available at http://localhost:11434.'
}

New-Item -ItemType Directory -Path $evidenceDirectory -Force | Out-Null

if (-not (Test-Path $pythonExecutable)) {
	python -m venv $venvRoot
	if ($LASTEXITCODE -ne 0) {
		throw 'The isolated Python environment for DeepEval could not be created.'
	}
}

$deepEvalPackage = Join-Path $venvRoot 'Lib\site-packages\deepeval'
$ollamaPackage = Join-Path $venvRoot 'Lib\site-packages\ollama'
if (-not (Test-Path $deepEvalPackage) -or -not (Test-Path $ollamaPackage)) {
	& $pythonExecutable -m pip install "deepeval==$DeepEvalVersion" 'ollama'
	if ($LASTEXITCODE -ne 0) {
		throw 'DeepEval dependencies could not be installed.'
	}
}

$env:DEEPEVAL_TELEMETRY_OPT_OUT = 'YES'
$env:VALIDATION_EVIDENCE_DIR = $evidenceDirectory

$nativeErrorPreference = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
& $pythonExecutable $scriptPath 2>&1 | Tee-Object -FilePath $logPath
$deepEvalExitCode = $LASTEXITCODE
$ErrorActionPreference = $nativeErrorPreference

if ($deepEvalExitCode -ne 0) {
	throw 'The DeepEval transcript quality validation failed.'
}
