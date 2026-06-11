param(
	[string]$SonarUrl = 'http://localhost:9000',
	[string]$ScannerImage = 'sonarsource/sonar-scanner-cli:latest',
	[string]$Token = $env:SONAR_TOKEN,
	[switch]$SkipScan
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$runtimeRoot = Join-Path $repositoryRoot '.runtime'
$snapshotRoot = Join-Path $runtimeRoot 'sonar-snapshots'
$evidenceRoot = Join-Path $repositoryRoot 'docs\validation\evidence'
$beforeRoot = Join-Path $snapshotRoot 'before'
$afterRoot = Join-Path $snapshotRoot 'after'

$beforeFiles = @(
	'apps/meteor/ee/app/livechat-enterprise/server/api/transcript.ts',
	'apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts'
)

$afterFiles = @(
	'apps/meteor/ee/app/livechat-enterprise/server/api/transcript.ts',
	'apps/meteor/ee/app/livechat-enterprise/server/api/requestPdfTranscriptRouteConfig.ts',
	'apps/meteor/ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler.ts',
	'apps/meteor/ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts'
)

$projects = @(
	@{
		Key = 'rocketchat-transcript-before'
		Name = 'Rocket.Chat Transcript PDF - Antes'
		Root = $beforeRoot
		Evidence = 'sonarqube-before.json'
	},
	@{
		Key = 'rocketchat-transcript-after'
		Name = 'Rocket.Chat Transcript PDF - Despues'
		Root = $afterRoot
		Evidence = 'sonarqube-after.json'
		Coverage = 'coverage/lcov.info'
	}
)

$metricKeys = @(
	'ncloc',
	'complexity',
	'cognitive_complexity',
	'code_smells',
	'bugs',
	'vulnerabilities',
	'security_hotspots',
	'duplicated_lines_density',
	'reliability_rating',
	'security_rating',
	'sqale_rating',
	'coverage',
	'line_coverage',
	'branch_coverage'
)

function Get-BasicAuthorizationHeader {
	param([Parameter(Mandatory)][string]$Credentials)

	$bytes = [Text.Encoding]::ASCII.GetBytes($Credentials)
	return "Basic $([Convert]::ToBase64String($bytes))"
}

function Invoke-SonarApi {
	param(
		[Parameter(Mandatory)][string]$Path,
		[string]$Method = 'Get',
		[hashtable]$Body
	)

	$headers = @{
		Authorization = Get-BasicAuthorizationHeader -Credentials "${Token}:"
	}

	$parameters = @{
		Uri = "$SonarUrl$Path"
		Method = $Method
		Headers = $headers
		TimeoutSec = 30
	}

	if ($Body) {
		$parameters.Body = $Body
	}

	return Invoke-RestMethod @parameters
}

function Get-OrCreateToken {
	if ($Token) {
		return
	}

	$adminHeader = Get-BasicAuthorizationHeader -Credentials 'admin:admin'
	$tokenName = "rocketchat-validation-$([DateTimeOffset]::UtcNow.ToUnixTimeSeconds())"
	$response = Invoke-RestMethod `
		-Method Post `
		-Uri "$SonarUrl/api/user_tokens/generate" `
		-Headers @{ Authorization = $adminHeader } `
		-Body @{ name = $tokenName } `
		-TimeoutSec 30
	$script:Token = $response.token
}

function Reset-SnapshotDirectory {
	if (Test-Path $snapshotRoot) {
		$resolvedRuntime = (Resolve-Path $runtimeRoot).Path.TrimEnd('\')
		$resolvedSnapshot = (Resolve-Path $snapshotRoot).Path
		if (-not $resolvedSnapshot.StartsWith("$resolvedRuntime\", [StringComparison]::OrdinalIgnoreCase)) {
			throw "Refusing to remove snapshot directory outside .runtime: $resolvedSnapshot"
		}
		Remove-Item -LiteralPath $resolvedSnapshot -Recurse -Force
	}

	New-Item -ItemType Directory -Path $beforeRoot -Force | Out-Null
	New-Item -ItemType Directory -Path $afterRoot -Force | Out-Null
	New-Item -ItemType Directory -Path $evidenceRoot -Force | Out-Null
}

function Write-Utf8File {
	param(
		[Parameter(Mandatory)][string]$Path,
		[Parameter(Mandatory)][string]$Content
	)

	$parent = Split-Path -Parent $Path
	New-Item -ItemType Directory -Path $parent -Force | Out-Null
	[IO.File]::WriteAllText($Path, $Content, [Text.UTF8Encoding]::new($false))
}

function New-BeforeSnapshot {
	foreach ($relativePath in $beforeFiles) {
		$content = (& git -C $repositoryRoot show "HEAD:$relativePath") -join "`n"
		if ($LASTEXITCODE -ne 0) {
			throw "Unable to read $relativePath from HEAD."
		}
		Write-Utf8File -Path (Join-Path $beforeRoot $relativePath) -Content "$content`n"
	}

	$tsconfig = [ordered]@{
		compilerOptions = [ordered]@{
			allowJs = $false
			module = 'ESNext'
			moduleResolution = 'Bundler'
			noEmit = $true
			noResolve = $true
			skipLibCheck = $true
			strict = $true
			target = 'ES2022'
		}
		files = $beforeFiles
	} | ConvertTo-Json -Depth 4
	Write-Utf8File -Path (Join-Path $beforeRoot 'tsconfig.sonar.json') -Content $tsconfig
}

function New-AfterSnapshot {
	foreach ($relativePath in $afterFiles) {
		$source = Join-Path $repositoryRoot $relativePath
		if (-not (Test-Path $source)) {
			throw "Current source file not found: $source"
		}

		$destination = Join-Path $afterRoot $relativePath
		New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force | Out-Null
		Copy-Item -LiteralPath $source -Destination $destination
	}

	$sourceCoverage = Join-Path $repositoryRoot 'apps\meteor\coverage\lcov.info'
	if (-not (Test-Path $sourceCoverage)) {
		throw 'LCOV coverage was not found. Run run-request-pdf-transcript-coverage.ps1 first.'
	}

	$coverageContent = Get-Content -LiteralPath $sourceCoverage -Raw
	$coverageContent = $coverageContent -replace 'SF:ee\\', 'SF:apps/meteor/ee/'
	$coverageContent = $coverageContent -replace '\\', '/'
	Write-Utf8File -Path (Join-Path $afterRoot 'coverage\lcov.info') -Content $coverageContent

	$tsconfig = [ordered]@{
		compilerOptions = [ordered]@{
			allowJs = $false
			module = 'ESNext'
			moduleResolution = 'Bundler'
			noEmit = $true
			noResolve = $true
			skipLibCheck = $true
			strict = $true
			target = 'ES2022'
		}
		files = $afterFiles
	} | ConvertTo-Json -Depth 4
	Write-Utf8File -Path (Join-Path $afterRoot 'tsconfig.sonar.json') -Content $tsconfig
}

function Invoke-Scanner {
	param([Parameter(Mandatory)][hashtable]$Project)

	$mount = "$($Project.Root):/usr/src"
	$scannerArguments = @(
		'run',
		'--rm',
		'--memory', '1200m',
		'-e', 'SONAR_HOST_URL=http://host.docker.internal:9000',
		'-e', "SONAR_TOKEN=$Token",
		'-e', 'SONAR_SCANNER_OPTS=-Xms128m -Xmx384m',
		'-v', $mount,
		$ScannerImage,
		"-Dsonar.projectKey=$($Project.Key)",
		"-Dsonar.projectName=$($Project.Name)",
		'-Dsonar.sources=apps/meteor/ee/app/livechat-enterprise/server',
		'-Dsonar.sourceEncoding=UTF-8',
		'-Dsonar.typescript.tsconfigPaths=tsconfig.sonar.json',
		'-Dsonar.javascript.node.maxspace=512',
		'-Dsonar.scanner.socketTimeout=600',
		'-Dsonar.qualitygate.wait=true',
		'-Dsonar.qualitygate.timeout=300',
		'-Dsonar.scm.disabled=true'
	)

	if ($Project.Coverage) {
		$scannerArguments += "-Dsonar.javascript.lcov.reportPaths=$($Project.Coverage)"
	}

	& docker @scannerArguments

	if ($LASTEXITCODE -ne 0) {
		throw "SonarScanner failed for $($Project.Key)."
	}
}

function Wait-ForQualityGate {
	param([Parameter(Mandatory)][string]$ProjectKey)

	$deadline = (Get-Date).AddMinutes(2)
	do {
		try {
			$response = Invoke-SonarApi -Path "/api/qualitygates/project_status?projectKey=$ProjectKey"
			if ($response.projectStatus.status -and $response.projectStatus.status -ne 'NONE') {
				return $response.projectStatus
			}
		} catch {
			Start-Sleep -Seconds 2
			continue
		}
		Start-Sleep -Seconds 2
	} while ((Get-Date) -lt $deadline)

	throw "Quality Gate result was not available for $ProjectKey."
}

function Export-ProjectEvidence {
	param([Parameter(Mandatory)][hashtable]$Project)

	$qualityGate = Wait-ForQualityGate -ProjectKey $Project.Key
	$metricList = $metricKeys -join ','
	$measuresResponse = Invoke-SonarApi -Path "/api/measures/component?component=$($Project.Key)&metricKeys=$metricList"
	$issues = Invoke-SonarApi -Path "/api/issues/search?componentKeys=$($Project.Key)&resolved=false&ps=100"

	$measures = [ordered]@{}
	foreach ($metric in $metricKeys) {
		$measure = $measuresResponse.component.measures | Where-Object metric -eq $metric | Select-Object -First 1
		$measures[$metric] = if ($measure) { $measure.value } else { $null }
	}

	$evidence = [ordered]@{
		generatedAt = (Get-Date).ToString('o')
		sonarUrl = $SonarUrl
		projectKey = $Project.Key
		projectName = $Project.Name
		qualityGate = $qualityGate.status
		qualityGateConditions = @($qualityGate.conditions)
		measures = $measures
		issues = @(
			$issues.issues | ForEach-Object {
				[ordered]@{
					key = $_.key
					rule = $_.rule
					severity = $_.severity
					type = $_.type
					component = $_.component
					line = $_.line
					message = $_.message
				}
			}
		)
	}

	$evidencePath = Join-Path $evidenceRoot $Project.Evidence
	$evidence | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $evidencePath -Encoding utf8
	return $evidence
}

function Write-Comparison {
	param(
		[Parameter(Mandatory)]$Before,
		[Parameter(Mandatory)]$After
	)

	$labels = [ordered]@{
		ncloc = 'Lineas de codigo'
		complexity = 'Complejidad ciclomatica'
		cognitive_complexity = 'Complejidad cognitiva'
		code_smells = 'Code smells'
		bugs = 'Bugs'
		vulnerabilities = 'Vulnerabilidades'
		security_hotspots = 'Hotspots de seguridad'
		duplicated_lines_density = 'Duplicacion (%)'
		reliability_rating = 'Rating de confiabilidad'
		security_rating = 'Rating de seguridad'
		sqale_rating = 'Rating de mantenibilidad'
		coverage = 'Cobertura total (%)'
		line_coverage = 'Cobertura de lineas (%)'
		branch_coverage = 'Cobertura de ramas (%)'
	}

	$lines = @(
		'# Comparacion SonarQube de la HU',
		'',
		"Fecha de ejecucion: $((Get-Date).ToString('dd/MM/yyyy HH:mm:ss zzz'))",
		'',
		'La medicion inicial se reconstruye desde `HEAD`, que contiene el codigo previo a la',
		'refactorizacion. La medicion final usa el arbol de trabajo actual. Ambos analisis',
		'cubren solamente los archivos productivos de la HU.',
		'',
		'| Metrica | Antes | Despues |',
		'| --- | ---: | ---: |'
	)

	foreach ($metric in $labels.Keys) {
		$beforeValue = if ($null -eq $Before.measures[$metric]) { 'N/D' } else { $Before.measures[$metric] }
		$afterValue = if ($null -eq $After.measures[$metric]) { 'N/D' } else { $After.measures[$metric] }
		$lines += "| $($labels[$metric]) | $beforeValue | $afterValue |"
	}

	$lines += @(
		'',
		"| Quality Gate | $($Before.qualityGate) | $($After.qualityGate) |",
		"| Hallazgos abiertos | $($Before.issues.Count) | $($After.issues.Count) |",
		'',
		'## Evidencia',
		'',
		'- `docs/validation/evidence/sonarqube-before.json`',
		'- `docs/validation/evidence/sonarqube-after.json`',
		"- SonarQube local: $SonarUrl"
	)

	$comparisonPath = Join-Path $repositoryRoot 'docs\validation\SONARQUBE_COMPARACION.md'
	$lines | Set-Content -LiteralPath $comparisonPath -Encoding utf8
}

try {
	$status = (Invoke-RestMethod -Uri "$SonarUrl/api/system/status" -TimeoutSec 10).status
	if ($status -ne 'UP') {
		throw "SonarQube is not ready. Current status: $status"
	}

	Get-OrCreateToken
	Reset-SnapshotDirectory
	New-BeforeSnapshot
	New-AfterSnapshot

	& (Join-Path $PSScriptRoot 'configure-sonarqube-quality-gate.ps1') `
		-SonarUrl $SonarUrl `
		-Token $Token

	$results = @()
	foreach ($project in $projects) {
		if (-not $SkipScan) {
			Write-Host "Scanning $($project.Name)..."
			Invoke-Scanner -Project $project
		}
		$results += Export-ProjectEvidence -Project $project
	}

	Write-Comparison -Before $results[0] -After $results[1]
	if ($results[1].qualityGate -ne 'OK') {
		throw "SonarQube Quality Gate failed for $($projects[1].Key)."
	}
	Write-Host 'SonarQube comparison completed.'
} finally {
	if (-not $env:SONAR_TOKEN) {
		$script:Token = $null
	}
}
