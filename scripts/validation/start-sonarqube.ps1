param(
	[int]$Port = 9000,
	[string]$ContainerName = 'sonarqube-validation',
	[string]$Image = 'sonarqube@sha256:17873f679ac62577ac33deed7b6bd4b08b4154d3711cf55485044d22533e9443'
)

$ErrorActionPreference = 'Stop'

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
	throw 'Docker is required to start SonarQube.'
}

$container = docker ps -a --filter "name=^/$ContainerName$" --format '{{.Names}}'
if ($container -eq $ContainerName) {
	docker start $ContainerName | Out-Null
} else {
	docker run -d `
		--name $ContainerName `
		--memory 1800m `
		-p "127.0.0.1:${Port}:9000" `
		-e SONAR_ES_BOOTSTRAP_CHECKS_DISABLE=true `
		-e SONAR_TELEMETRY_ENABLE=false `
		-e 'SONAR_WEB_JAVAOPTS=-Xms128m -Xmx384m' `
		-e 'SONAR_CE_JAVAOPTS=-Xms128m -Xmx256m' `
		-e 'SONAR_SEARCH_JAVAOPTS=-Xms384m -Xmx384m -XX:MaxDirectMemorySize=256m' `
		-v 'sonarqube-validation-data:/opt/sonarqube/data' `
		-v 'sonarqube-validation-extensions:/opt/sonarqube/extensions' `
		-v 'sonarqube-validation-logs:/opt/sonarqube/logs' `
		$Image | Out-Null
}

if ($LASTEXITCODE -ne 0) {
	throw 'SonarQube could not be started.'
}

$statusUrl = "http://localhost:$Port/api/system/status"
$deadline = (Get-Date).AddMinutes(4)

do {
	try {
		$status = (Invoke-RestMethod -Uri $statusUrl -TimeoutSec 5).status
		if ($status -eq 'UP') {
			Write-Host "SonarQube is running at http://localhost:$Port"
			exit 0
		}
	} catch {
		$status = 'STARTING'
	}

	Write-Host "SonarQube status: $status"
	Start-Sleep -Seconds 5
} while ((Get-Date) -lt $deadline)

docker logs --tail 100 $ContainerName
throw 'SonarQube did not reach UP status within four minutes.'
