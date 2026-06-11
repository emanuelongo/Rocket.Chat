param(
	[string]$NodeVersion = '22.22.3',
	[string]$MongoContainer = 'rocketchat-validation-mongodb-1'
)

$ErrorActionPreference = 'Stop'

$repositoryRoot = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$runtimeRoot = Join-Path $repositoryRoot '.runtime'
$nodeRoot = Join-Path $runtimeRoot "node-v$NodeVersion-win-x64"
$nodeExecutable = Join-Path $nodeRoot 'node.exe'
$yarnExecutable = Join-Path $repositoryRoot '.yarn\releases\yarn-4.12.0.cjs'
$username = 'rocketchat.internal.admin.test'

if (-not (Test-Path $nodeExecutable)) {
	throw "Portable Node.js was not found at $nodeExecutable. Run run-request-pdf-transcript-tests.ps1 first."
}

$passwordHash = & $nodeExecutable $yarnExecutable `
	workspace '@rocket.chat/meteor' `
	node -e "const crypto = require('node:crypto'); const bcrypt = require('bcrypt'); const digest = crypto.createHash('sha256').update('$username').digest('hex'); console.log(bcrypt.hashSync(digest, 10))"

if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($passwordHash)) {
	throw 'The test administrator password could not be hashed.'
}

$mongoScript = @'
const database = db.getSiblingDB('rocketchat');
const now = new Date();
database.users.updateOne(
	{ _id: '__USERNAME__' },
	{
		$set: {
			username: '__USERNAME__',
			name: 'RocketChat Internal Admin Test',
			emails: [{ address: '__USERNAME__@rocket.chat', verified: true }],
			roles: ['user', 'admin'],
			active: true,
			type: 'user',
			status: 'offline',
			statusDefault: 'online',
			utcOffset: 0,
			services: { password: { bcrypt: '__PASSWORD_HASH__' } },
			requirePasswordChange: false,
			_updatedAt: now
		},
		$setOnInsert: { createdAt: now }
	},
	{ upsert: true }
);
print('API test administrator ready.');
'@

$mongoScript = $mongoScript.Replace('__USERNAME__', $username).Replace('__PASSWORD_HASH__', $passwordHash.Trim())

& docker exec -e HOME=/tmp $MongoContainer mongosh --quiet --eval $mongoScript

if ($LASTEXITCODE -ne 0) {
	throw 'The API test administrator could not be created.'
}
