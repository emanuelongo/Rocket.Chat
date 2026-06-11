param(
	[string]$ContainerName = 'sonarqube-validation'
)

$ErrorActionPreference = 'Stop'

$runningContainer = docker ps --filter "name=^/$ContainerName$" --format '{{.Names}}'
if ($runningContainer -ne $ContainerName) {
	Write-Host 'SonarQube is already stopped.'
	exit 0
}

docker stop $ContainerName | Out-Null
if ($LASTEXITCODE -ne 0) {
	throw 'SonarQube could not be stopped.'
}

Write-Host 'SonarQube stopped. Its analysis data remains in the container.'
