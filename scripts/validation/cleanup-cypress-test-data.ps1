param(
	[string]$MongoContainer = 'rocketchat-validation-mongodb-1'
)

$ErrorActionPreference = 'Stop'

$containerExists = & docker ps -a --filter "name=^/$MongoContainer$" --format '{{.Names}}'
if ($LASTEXITCODE -ne 0 -or $containerExists -ne $MongoContainer) {
	throw "MongoDB container '$MongoContainer' was not found."
}

$mongoScript = @'
const database = db.getSiblingDB('rocketchat');
const tokenPattern = /^cypress-transcript-/;
const rooms = database.rocketchat_room
	.find({ 'v.token': tokenPattern }, { _id: 1, contactId: 1, pdfTranscriptFileId: 1 })
	.toArray();
const visitors = database.rocketchat_livechat_visitor.find({ token: tokenPattern }, { _id: 1 }).toArray();
const roomIds = rooms.map(({ _id }) => _id);
const visitorIds = visitors.map(({ _id }) => _id);
const contactIds = rooms.map(({ contactId }) => contactId).filter(Boolean);
const uploadIds = rooms.map(({ pdfTranscriptFileId }) => pdfTranscriptFileId).filter(Boolean);

const result = {
	messages: database.rocketchat_message.deleteMany({ rid: { $in: roomIds } }).deletedCount,
	subscriptions: database.rocketchat_subscription.deleteMany({ rid: { $in: roomIds } }).deletedCount,
	inquiries: database.rocketchat_livechat_inquiry.deleteMany({
		$or: [{ rid: { $in: roomIds } }, { 'v._id': { $in: visitorIds } }, { 'v.token': tokenPattern }],
	}).deletedCount,
	rooms: database.rocketchat_room.deleteMany({ _id: { $in: roomIds } }).deletedCount,
	visitors: database.rocketchat_livechat_visitor.deleteMany({ token: tokenPattern }).deletedCount,
	contacts: database.rocketchat_livechat_contact.deleteMany({ _id: { $in: contactIds } }).deletedCount,
	uploads: database.rocketchat_uploads.deleteMany({ _id: { $in: uploadIds } }).deletedCount,
	uploadFiles: database['rocketchat_uploads.files'].deleteMany({ _id: { $in: uploadIds } }).deletedCount,
	uploadChunks: database['rocketchat_uploads.chunks'].deleteMany({ files_id: { $in: uploadIds } }).deletedCount,
};

print(JSON.stringify(result));
'@

$result = & docker exec -e HOME=/tmp $MongoContainer mongosh --quiet --eval $mongoScript
if ($LASTEXITCODE -ne 0) {
	throw 'Cypress test data could not be cleaned from MongoDB.'
}

Write-Host "Cypress test data cleanup: $result"
