param(
	[string]$SonarUrl = 'http://localhost:9000',
	[string]$Token = $env:SONAR_TOKEN,
	[string]$GateName = 'Rocket.Chat HU - Coverage 80',
	[string]$ProjectKey = 'rocketchat-transcript-after',
	[double]$MinimumCoverage = 80
)

$ErrorActionPreference = 'Stop'

if (-not $Token) {
	throw 'SONAR_TOKEN is required to configure the Quality Gate.'
}

function Get-BasicAuthorizationHeader {
	$bytes = [Text.Encoding]::ASCII.GetBytes("${Token}:")
	return "Basic $([Convert]::ToBase64String($bytes))"
}

function Invoke-SonarApi {
	param(
		[Parameter(Mandatory)][string]$Path,
		[string]$Method = 'Get',
		[hashtable]$Body
	)

	$parameters = @{
		Uri = "$SonarUrl$Path"
		Method = $Method
		Headers = @{ Authorization = Get-BasicAuthorizationHeader }
		TimeoutSec = 30
	}

	if ($Body) {
		$parameters.Body = $Body
	}

	return Invoke-RestMethod @parameters
}

$projects = Invoke-SonarApi -Path "/api/projects/search?projects=$([Uri]::EscapeDataString($ProjectKey))"
$project = $projects.components | Where-Object key -eq $ProjectKey | Select-Object -First 1
if (-not $project) {
	Invoke-SonarApi -Path '/api/projects/create' -Method Post -Body @{
		project = $ProjectKey
		name = $ProjectKey
	} | Out-Null
}

$gates = Invoke-SonarApi -Path '/api/qualitygates/list'
$gate = $gates.qualitygates | Where-Object name -eq $GateName | Select-Object -First 1

if (-not $gate) {
	Invoke-SonarApi -Path '/api/qualitygates/create' -Method Post -Body @{ name = $GateName } | Out-Null
}

$gateDetails = Invoke-SonarApi -Path "/api/qualitygates/show?name=$([Uri]::EscapeDataString($GateName))"
$coverageCondition = $gateDetails.conditions | Where-Object metric -eq 'coverage' | Select-Object -First 1
$threshold = $MinimumCoverage.ToString([Globalization.CultureInfo]::InvariantCulture)

if ($coverageCondition) {
	Invoke-SonarApi -Path '/api/qualitygates/update_condition' -Method Post -Body @{
		id = $coverageCondition.id
		metric = 'coverage'
		op = 'LT'
		error = $threshold
	} | Out-Null
} else {
	Invoke-SonarApi -Path '/api/qualitygates/create_condition' -Method Post -Body @{
		gateName = $GateName
		metric = 'coverage'
		op = 'LT'
		error = $threshold
	} | Out-Null
}

Invoke-SonarApi -Path '/api/qualitygates/select' -Method Post -Body @{
	gateName = $GateName
	projectKey = $ProjectKey
} | Out-Null

Write-Host "Quality Gate '$GateName' requires coverage >= $threshold% for project '$ProjectKey'."
