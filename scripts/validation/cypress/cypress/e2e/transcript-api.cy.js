describe('Transcript PDF API E2E', () => {
	let admin;
	const contextsToCleanup = [];

	before(() => {
		cy.task('ensureAdminEnvironment').then((credentials) => {
			admin = credentials;
		});
	});

	beforeEach(() => {
		expect(admin, 'validation administrator').to.exist;
		cy.loginRocketChat(admin, '/');
		cy.get('body').type('{esc}', { force: true });
	});

	after(() => {
		cy.wrap(contextsToCleanup).each(({ token, roomId }) => cy.task('cleanupVisitor', { token, roomId }));
	});

	it('E2E-CYP-API-01 rechaza solicitudes sin autenticacion', () => {
		cy.apiRequest({
			method: 'POST',
			endpoint: 'omnichannel/unknown/request-transcript',
			failOnStatusCode: false,
		})
			.its('status')
			.should('eq', 401);
	});

	it('E2E-CYP-API-02 rechaza usuarios sin permiso', () => {
		const username = `cypress.validation.${Date.now()}`;
		cy.apiRequest({
			method: 'POST',
			endpoint: 'users.create',
			credentials: admin,
			body: {
				email: `${username}@example.com`,
				name: username,
				username,
				password: 'R0ck3t.ch@tP@ssw0rd1234.!',
				roles: ['user'],
				verified: true,
			},
		}).then(({ body }) => {
			const userId = body.user._id;
			cy.task('login', { username, password: 'R0ck3t.ch@tP@ssw0rd1234.!' }).then((credentials) => {
				cy.apiRequest({
					method: 'POST',
					endpoint: 'omnichannel/unknown/request-transcript',
					credentials,
					failOnStatusCode: false,
				})
					.its('status')
					.should('eq', 403);
			});
			cy.task('cleanupUser', { userId });
		});
	});

	it('E2E-CYP-API-03 rechaza una sala inexistente', () => {
		cy.apiRequest({
			method: 'POST',
			endpoint: 'omnichannel/unknown/request-transcript',
			credentials: admin,
			failOnStatusCode: false,
		})
			.its('status')
			.should('eq', 400);
	});

	it('E2E-CYP-API-04 rechaza una sala abierta', () => {
		cy.task('prepareOpenRoom', { namePrefix: 'Cypress Open API Visitor' }).then((context) => {
			contextsToCleanup.push({ token: context.visitor.token, roomId: context.roomId });
			cy.apiRequest({
				method: 'POST',
				endpoint: `omnichannel/${context.roomId}/request-transcript`,
				credentials: context.credentials,
				failOnStatusCode: false,
			})
				.its('status')
				.should('eq', 400);
		});
	});

	it('E2E-CYP-API-05 genera el PDF para una sala cerrada y atendida', () => {
		cy.task('prepareClosedRoom', { namePrefix: 'Cypress Generated API Visitor' }).then((context) => {
			contextsToCleanup.push({ token: context.visitor.token, roomId: context.roomId });
			cy.apiRequest({
				method: 'POST',
				endpoint: `omnichannel/${context.roomId}/request-transcript`,
				credentials: context.credentials,
			})
				.its('status')
				.should('eq', 200);
			cy.task('waitForPdf', { roomId: context.roomId }).its('fileId').should('be.a', 'string').and('not.be.empty');
		});
	});

	it('E2E-CYP-API-06 conserva la idempotencia cuando el PDF ya existe', () => {
		cy.task('prepareClosedRoom', { namePrefix: 'Cypress Idempotent API Visitor' }).then((context) => {
			contextsToCleanup.push({ token: context.visitor.token, roomId: context.roomId });
			cy.apiRequest({
				method: 'POST',
				endpoint: `omnichannel/${context.roomId}/request-transcript`,
				credentials: context.credentials,
			})
				.its('status')
				.should('eq', 200);
			cy.task('waitForPdf', { roomId: context.roomId }).then(({ fileId: originalFileId }) => {
				cy.apiRequest({
					method: 'POST',
					endpoint: `omnichannel/${context.roomId}/request-transcript`,
					credentials: context.credentials,
				})
					.its('status')
					.should('eq', 200);
				cy.task('waitForPdf', { roomId: context.roomId }).its('fileId').should('eq', originalFileId);
			});
		});
	});
});
