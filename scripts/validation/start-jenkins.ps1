param(
	[string]$Token = $env:SONAR_TOKEN,
	[int]$Port = 8080,
	[string]$ContainerName = 'jenkins-validation',
	[string]$ImageName = 'rocketchat-validation-jenkins'
)

$ErrorActionPreference = 'Stop'

if (-not $Token) {
	throw 'SONAR_TOKEN is required to configure the Jenkins credential.'
}

$repositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$runtimeRoot = Join-Path $repositoryRoot '.runtime'
$agentRoot = Join-Path $runtimeRoot 'jenkins-agent'
$agentJar = Join-Path $runtimeRoot 'jenkins-agent.jar'
$agentName = 'windows-validation-agent'

New-Item -ItemType Directory -Path $agentRoot -Force | Out-Null

docker build `
	-f (Join-Path $repositoryRoot 'scripts\validation\jenkins\Dockerfile') `
	-t $ImageName `
	$repositoryRoot
if ($LASTEXITCODE -ne 0) {
	throw 'Jenkins validation image could not be built.'
}

$existing = docker ps -a --filter "name=^/$ContainerName$" --format '{{.Names}}'
if ($existing -eq $ContainerName) {
	docker rm -f $ContainerName | Out-Null
}

docker run -d `
	--name $ContainerName `
	--memory 700m `
	-p "127.0.0.1:${Port}:8080" `
	-p '127.0.0.1:50000:50000' `
	-e 'JAVA_OPTS=-Djenkins.install.runSetupWizard=false -Xms128m -Xmx384m' `
	-e "JENKINS_SONAR_TOKEN=$Token" `
	-v "${repositoryRoot}:/workspace" `
	-v 'jenkins-validation-home:/var/jenkins_home' `
	$ImageName | Out-Null
if ($LASTEXITCODE -ne 0) {
	throw 'Jenkins could not be started.'
}

$jenkinsUrl = "http://localhost:$Port"
$deadline = (Get-Date).AddMinutes(5)
do {
	try {
		$response = Invoke-WebRequest -Uri "$jenkinsUrl/login" -UseBasicParsing -TimeoutSec 5
		if ($response.StatusCode -eq 200) {
			break
		}
	} catch {
		Start-Sleep -Seconds 5
	}
} while ((Get-Date) -lt $deadline)

if (-not $response -or $response.StatusCode -ne 200) {
	docker logs --tail 150 $ContainerName
	throw 'Jenkins did not become ready.'
}

$secretDeadline = (Get-Date).AddMinutes(2)
do {
	$secret = docker exec $ContainerName sh -c 'cat /var/jenkins_home/windows-agent-secret 2>/dev/null'
	if ($LASTEXITCODE -eq 0 -and $secret) {
		break
	}
	Start-Sleep -Seconds 2
} while ((Get-Date) -lt $secretDeadline)

if (-not $secret) {
	docker logs --tail 150 $ContainerName
	throw 'The Jenkins agent secret was not generated.'
}

$existingAgents = Get-CimInstance Win32_Process |
	Where-Object {
		$_.Name -eq 'java.exe' -and
		$_.CommandLine -like "*jenkins-agent.jar*" -and
		$_.CommandLine -like "*$agentName*"
	}
foreach ($existingAgent in $existingAgents) {
	Stop-Process -Id $existingAgent.ProcessId -Force
}
if ($existingAgents) {
	Start-Sleep -Seconds 2
}

Invoke-WebRequest -Uri "$jenkinsUrl/jnlpJars/agent.jar" -OutFile $agentJar -UseBasicParsing

$javaExecutable = 'java.exe'
$preferredJava = 'C:\Program Files\Java\jdk-22\bin\java.exe'
if (Test-Path $preferredJava) {
	$javaExecutable = $preferredJava
}

Start-Process `
	-FilePath $javaExecutable `
	-ArgumentList @(
		'-jar', "`"$agentJar`"",
		'-url', $jenkinsUrl,
		'-secret', $secret.Trim(),
		'-name', $agentName,
		'-workDir', "`"$agentRoot`""
	) `
	-WindowStyle Hidden

$agentDeadline = (Get-Date).AddMinutes(2)
do {
	try {
		$agent = Invoke-RestMethod -Uri "$jenkinsUrl/computer/$agentName/api/json" -TimeoutSec 5
		if (-not $agent.offline) {
			Write-Host "Jenkins is running at $jenkinsUrl with the Windows agent online."
			exit 0
		}
	} catch {
	}
	Start-Sleep -Seconds 3
} while ((Get-Date) -lt $agentDeadline)

throw 'The Jenkins Windows agent did not connect.'
