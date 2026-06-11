const { After, Before, Given, Then, When } = require('@badeball/cypress-cucumber-preprocessor');

const regularUserPassword = 'R0ck3t.ch@tP@ssw0rd1234.!';

let scenario;

const requestTranscript = () => {
	cy.apiRequest({
		method: 'POST',
		endpoint: `omnichannel/${scenario.roomId}/request-transcript`,
		credentials: scenario.credentials,
		failOnStatusCode: false,
	}).then((response) => {
		scenario.response = response;
	});
};

Before(() => {
	scenario = {
		roomId: 'unknown',
	};

	cy.task('ensureAdminEnvironment').then((admin) => {
		scenario.admin = admin;
		cy.loginRocketChat(admin, '/');
		cy.get('body').type('{esc}', { force: true });
	});
});

After(() => {
	if (scenario.visitorToken) {
		cy.task('cleanupVisitor', { token: scenario.visitorToken, roomId: scenario.roomId });
	}
	if (scenario.userId) {
		cy.task('cleanupUser', { userId: scenario.userId });
	}
});

Given('the requester is not authenticated', () => {
	scenario.credentials = undefined;
});

Given('an authenticated user without the request-pdf-transcript permission', () => {
	const username = `cucumber.validation.${Date.now()}`;
	cy.apiRequest({
		method: 'POST',
		endpoint: 'users.create',
		credentials: scenario.admin,
		body: {
			email: `${username}@example.com`,
			name: username,
			username,
			password: regularUserPassword,
			roles: ['user'],
			verified: true,
		},
	}).then(({ body }) => {
		scenario.userId = body.user._id;
		cy.task('login', { username, password: regularUserPassword }).then((credentials) => {
			scenario.credentials = credentials;
		});
	});
});

Given('an authenticated administrator', () => {
	scenario.credentials = scenario.admin;
});

Given('the requested room does not exist', () => {
	scenario.roomId = 'unknown';
});

Given('an open omnichannel room', () => {
	cy.task('prepareOpenRoom', { namePrefix: 'Cucumber Open Visitor' }).then((context) => {
		scenario.credentials = context.credentials;
		scenario.roomId = context.roomId;
		scenario.visitorToken = context.visitor.token;
	});
});

Given('a closed omnichannel room that was served by an agent', () => {
	cy.task('prepareClosedRoom', { namePrefix: 'Cucumber Closed Visitor' }).then((context) => {
		scenario.credentials = context.credentials;
		scenario.roomId = context.roomId;
		scenario.visitorToken = context.visitor.token;
	});
});

Given('a room with an existing PDF transcript', () => {
	cy.task('prepareClosedRoom', { namePrefix: 'Cucumber Existing PDF Visitor' }).then((context) => {
		scenario.credentials = context.credentials;
		scenario.roomId = context.roomId;
		scenario.visitorToken = context.visitor.token;
		requestTranscript();
		cy.task('waitForPdf', { roomId: scenario.roomId }).then(({ fileId }) => {
			scenario.originalFileId = fileId;
		});
	});
});

When('the requester asks for a PDF transcript', requestTranscript);
When('the user asks for a PDF transcript', requestTranscript);
When('the administrator asks for a PDF transcript', requestTranscript);
When('the administrator asks for its PDF transcript', requestTranscript);
When('the agent asks for its PDF transcript', requestTranscript);
When('the agent asks for the PDF transcript again', requestTranscript);

Then('the API responds with status {int}', (expectedStatus) => {
	expect(scenario.response.status).to.eq(expectedStatus);
});

Then('the room receives a pdfTranscriptFileId', () => {
	cy.task('waitForPdf', { roomId: scenario.roomId }).its('fileId').should('be.a', 'string').and('not.be.empty');
});

Then('no duplicate transcript is generated', () => {
	cy.task('waitForPdf', { roomId: scenario.roomId }).its('fileId').should('eq', scenario.originalFileId);
});
