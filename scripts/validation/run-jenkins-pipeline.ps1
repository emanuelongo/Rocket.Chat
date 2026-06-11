param(
	[int]$Port = 8080,
	[string]$JobName = 'rocketchat-transcript-validation',
	[switch]$RunCypressE2E
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$evidenceRoot = Join-Path $repositoryRoot 'docs\validation\evidence'
$jenkinsUrl = "http://localhost:$Port"

New-Item -ItemType Directory -Path $evidenceRoot -Force | Out-Null

$jobUrl = "$jenkinsUrl/job/$JobName"
$session = New-Object Microsoft.PowerShell.Commands.WebRequestSession
$crumb = Invoke-RestMethod -Uri "$jenkinsUrl/crumbIssuer/api/json" -WebSession $session -TimeoutSec 10
$headers = @{ $crumb.crumbRequestField = $crumb.crumb }
$pipelinePath = Join-Path $repositoryRoot 'Jenkinsfile.validation'
$jobConfigContent = (Invoke-WebRequest -Uri "$jobUrl/config.xml" -WebSession $session -UseBasicParsing -TimeoutSec 30).Content
[xml]$jobConfig = $jobConfigContent -replace '^<\?xml version="1\.1"', '<?xml version="1.0"'
$pipelineNode = $jobConfig.SelectSingleNode('/flow-definition/definition/script')
if (-not $pipelineNode) {
	throw "Jenkins job '$JobName' does not contain a pipeline script node."
}
$pipelineNode.InnerText = [string](Get-Content -LiteralPath $pipelinePath -Raw)
Invoke-WebRequest `
	-Method Post `
	-Uri "$jobUrl/config.xml" `
	-Headers $headers `
	-WebSession $session `
	-ContentType 'application/xml' `
	-Body $jobConfig.OuterXml `
	-UseBasicParsing | Out-Null

$job = Invoke-RestMethod -Uri "$jobUrl/api/json" -WebSession $session -TimeoutSec 10
$buildNumber = $job.nextBuildNumber
$buildUri = if ($RunCypressE2E) {
	"$jobUrl/buildWithParameters?RUN_CYPRESS_E2E=true"
} else {
	"$jobUrl/build"
}
Invoke-WebRequest -Method Post -Uri $buildUri -Headers $headers -WebSession $session -UseBasicParsing | Out-Null

$queueDeadline = (Get-Date).AddMinutes(2)
do {
	Start-Sleep -Seconds 2
	try {
		$build = Invoke-RestMethod -Uri "$jobUrl/$buildNumber/api/json" -TimeoutSec 5
		if ($build.number -eq $buildNumber) {
			break
		}
	} catch {
	}
} while ((Get-Date) -lt $queueDeadline)

if (-not $build -or $build.number -ne $buildNumber) {
	throw 'Jenkins did not create a build.'
}

$buildDeadline = (Get-Date).AddMinutes(20)
do {
	Start-Sleep -Seconds 5
	try {
		$build = Invoke-RestMethod -Uri "$jobUrl/$($build.number)/api/json" -TimeoutSec 30
	} catch {
		Write-Host "Jenkins API is temporarily unavailable; build #$buildNumber is still being monitored."
		continue
	}
	$displayResult = if ($build.result) { $build.result } else { 'RUNNING' }
	Write-Host "Jenkins build #$($build.number): $displayResult"
} while ($build.building -and (Get-Date) -lt $buildDeadline)

$logPath = Join-Path $evidenceRoot "jenkins-build-$($build.number).log"
Invoke-WebRequest -Uri "$jobUrl/$($build.number)/consoleText" -OutFile $logPath -UseBasicParsing

$summary = [ordered]@{
	generatedAt = (Get-Date).ToString('o')
	job = $JobName
	build = $build.number
	result = $build.result
	runCypressE2E = [bool]$RunCypressE2E
	url = $build.url
	log = "docs/validation/evidence/jenkins-build-$($build.number).log"
}
$summary | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $evidenceRoot 'jenkins-pipeline.json') -Encoding utf8

if ($build.building) {
	throw 'Jenkins build timed out.'
}

if ($build.result -ne 'SUCCESS') {
	throw "Jenkins build #$($build.number) finished with $($build.result)."
}

Write-Host "Jenkins build #$($build.number) passed."
