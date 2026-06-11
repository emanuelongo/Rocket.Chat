param(
	[string]$Release = '8.0.1',
	[int]$Port = 3000,
	[switch]$TestMode
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$runtimeRoot = Join-Path $repositoryRoot '.runtime'
$composeRoot = Join-Path $runtimeRoot 'rocketchat-compose'
$composeRepository = 'https://github.com/RocketChat/rocketchat-compose.git'
$projectName = 'rocketchat-validation'
$testModeComposeFile = Join-Path $repositoryRoot 'scripts\validation\docker-compose.test-mode.yml'

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
	throw 'Docker is required to start Rocket.Chat.'
}

$dockerServerVersion = docker version --format '{{.Server.Version}}'
if ($LASTEXITCODE -ne 0) {
	throw 'Docker Desktop is not running.'
}

Write-Host "Docker server $dockerServerVersion detected."

New-Item -ItemType Directory -Path $runtimeRoot -Force | Out-Null

if (Test-Path (Join-Path $composeRoot '.git')) {
	git -C $composeRoot pull --ff-only
} else {
	git clone --depth 1 $composeRepository $composeRoot
}

$environment = @"
REG_TOKEN=
DOMAIN=localhost
ROOT_URL=http://localhost:$Port
RELEASE=$Release
LETSENCRYPT_ENABLED=false
LETSENCRYPT_EMAIL=demo@example.com
TRAEFIK_PROTOCOL=http

MONGODB_BIND_IP=127.0.0.1
MONGODB_PORT_NUMBER=27017
NATS_PORT_NUMBER=4222
NATS_BIND_IP=127.0.0.1

BIND_IP=127.0.0.1
HOST_PORT=$Port
"@

Set-Content -LiteralPath (Join-Path $composeRoot '.env') -Value $environment -Encoding utf8

$composeArguments = @(
	'compose',
	'-p', $projectName,
	'-f', (Join-Path $composeRoot 'compose.database.yml'),
	'-f', (Join-Path $composeRoot 'compose.yml')
)

if ($TestMode) {
	$composeArguments += @('-f', $testModeComposeFile)
}

$composeArguments += @('up', '-d')

& docker @composeArguments

if ($LASTEXITCODE -ne 0) {
	throw 'Rocket.Chat containers could not be started.'
}

$infoUrl = "http://localhost:$Port/api/info"
$deadline = (Get-Date).AddMinutes(5)

do {
	try {
		$response = Invoke-RestMethod -Uri $infoUrl -TimeoutSec 5
		Write-Host "Rocket.Chat $($response.version) is running at http://localhost:$Port"
		exit 0
	} catch {
		Start-Sleep -Seconds 5
	}
} while ((Get-Date) -lt $deadline)

$logArguments = @(
	'compose',
	'-p', $projectName,
	'-f', (Join-Path $composeRoot 'compose.database.yml'),
	'-f', (Join-Path $composeRoot 'compose.yml')
)

if ($TestMode) {
	$logArguments += @('-f', $testModeComposeFile)
}

$logArguments += @('logs', '--tail', '100', 'rocketchat')

& docker @logArguments

throw "Rocket.Chat did not answer at $infoUrl within five minutes."
