param(
	[string]$ContainerName = 'jenkins-validation'
)

$ErrorActionPreference = 'Stop'

$agents = Get-CimInstance Win32_Process |
	Where-Object { $_.CommandLine -like '*jenkins-agent.jar*windows-validation-agent*' }
foreach ($agent in $agents) {
	Stop-Process -Id $agent.ProcessId -Force
}

$running = docker ps --filter "name=^/$ContainerName$" --format '{{.Names}}'
if ($running -eq $ContainerName) {
	docker stop $ContainerName | Out-Null
}

Write-Host 'Jenkins controller and Windows agent stopped.'
