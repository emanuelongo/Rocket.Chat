param(
	[string]$SonarUrl = 'http://localhost:9000',
	[string]$Token = $env:SONAR_TOKEN,
	[string]$ProjectKey = 'rocketchat-transcript-ci',
	[string]$ProjectName = 'Rocket.Chat Transcript PDF - CI',
	[double]$MinimumCoverage = 80,
	[string]$ScannerImage = 'sonarsource/sonar-scanner-cli:latest'
)

$ErrorActionPreference = 'Stop'

if (-not $Token) {
	throw 'SONAR_TOKEN is required to run the SonarQube analysis.'
}

$repositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$meteorRoot = Join-Path $repositoryRoot 'apps\meteor'
$lcovPath = Join-Path $meteorRoot 'coverage\lcov.info'
$evidencePath = Join-Path $repositoryRoot 'docs\validation\evidence\sonarqube-ci.json'

if (-not (Test-Path $lcovPath)) {
	throw 'LCOV coverage was not found. Run run-request-pdf-transcript-coverage.ps1 first.'
}

& (Join-Path $PSScriptRoot 'configure-sonarqube-quality-gate.ps1') `
	-SonarUrl $SonarUrl `
	-Token $Token `
	-ProjectKey $ProjectKey `
	-MinimumCoverage $MinimumCoverage

$mount = "${meteorRoot}:/usr/src"
$inclusions = @(
	'ee/app/livechat-enterprise/server/api/transcript.ts',
	'ee/app/livechat-enterprise/server/api/requestPdfTranscriptRouteConfig.ts',
	'ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts',
	'ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts'
) -join ','

& docker run --rm `
	--memory 1200m `
	-e 'SONAR_HOST_URL=http://host.docker.internal:9000' `
	-e "SONAR_TOKEN=$Token" `
	-e 'SONAR_SCANNER_OPTS=-Xms128m -Xmx384m' `
	-v $mount `
	$ScannerImage `
	"-Dsonar.projectKey=$ProjectKey" `
	"-Dsonar.projectName=$ProjectName" `
	'-Dsonar.sources=ee/app/livechat-enterprise/server' `
	"-Dsonar.inclusions=$inclusions" `
	'-Dsonar.javascript.lcov.reportPaths=coverage/lcov.info' `
	'-Dsonar.typescript.tsconfigPaths=tsconfig.sonar-validation.json' `
	'-Dsonar.sourceEncoding=UTF-8' `
	'-Dsonar.javascript.node.maxspace=512' `
	'-Dsonar.scanner.socketTimeout=600' `
	'-Dsonar.qualitygate.wait=true' `
	'-Dsonar.qualitygate.timeout=300' `
	'-Dsonar.scm.disabled=true'

if ($LASTEXITCODE -ne 0) {
	throw 'SonarQube analysis or Quality Gate failed.'
}

$basic = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("${Token}:"))
$headers = @{ Authorization = "Basic $basic" }
$qualityGate = Invoke-RestMethod `
	-Uri "$SonarUrl/api/qualitygates/project_status?projectKey=$ProjectKey" `
	-Headers $headers `
	-TimeoutSec 30
$measures = Invoke-RestMethod `
	-Uri "$SonarUrl/api/measures/component?component=$ProjectKey&metricKeys=coverage,line_coverage,branch_coverage,bugs,vulnerabilities,code_smells,duplicated_lines_density" `
	-Headers $headers `
	-TimeoutSec 30

$measureValues = [ordered]@{}
foreach ($measure in $measures.component.measures) {
	$measureValues[$measure.metric] = $measure.value
}

$evidence = [ordered]@{
	generatedAt = (Get-Date).ToString('o')
	projectKey = $ProjectKey
	qualityGate = $qualityGate.projectStatus.status
	conditions = @($qualityGate.projectStatus.conditions)
	measures = $measureValues
}

$evidence | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $evidencePath -Encoding utf8

$coverage = [double]::Parse($measureValues.coverage, [Globalization.CultureInfo]::InvariantCulture)
if ($qualityGate.projectStatus.status -ne 'OK' -or $coverage -lt $MinimumCoverage) {
	throw "Quality Gate failed. Coverage: $coverage%; required: $MinimumCoverage%."
}

Write-Host "Quality Gate OK. SonarQube coverage: $coverage%."
