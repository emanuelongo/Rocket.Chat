describe('Transcript PDF security and performance', () => {
	let admin;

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

	it('SEC-CYP-01 rechaza un token falsificado', () => {
		cy.apiRequest({
			method: 'POST',
			endpoint: 'omnichannel/unknown/request-transcript',
			credentials: { authToken: 'forged-token', userId: 'forged-user' },
			failOnStatusCode: false,
		})
			.its('status')
			.should('eq', 401);
	});

	it('SEC-CYP-02 rechaza identificadores con forma de inyeccion', () => {
		const maliciousRoomId = encodeURIComponent(`' OR 1=1 --`);
		cy.apiRequest({
			method: 'POST',
			endpoint: `omnichannel/${maliciousRoomId}/request-transcript`,
			credentials: admin,
			failOnStatusCode: false,
		})
			.its('status')
			.should('eq', 400);
	});

	it('SEC-CYP-03 no expone la operacion mediante GET', () => {
		cy.apiRequest({
			endpoint: 'omnichannel/unknown/request-transcript',
			credentials: admin,
			failOnStatusCode: false,
		})
			.its('status')
			.should('be.oneOf', [404, 405]);
	});

	it('PERF-CYP-01 soporta concurrencia e idempotencia dentro de los umbrales', () => {
		cy.task('runPerformanceScenario', null, { timeout: 180_000 }).then((result) => {
			expect(result.concurrentGeneration.successRate).to.eq(1);
			expect(result.concurrentIdempotency.successRate).to.eq(1);
			expect(result.concurrentGeneration.p95Ms).to.be.lessThan(15_000);
			expect(result.concurrentIdempotency.p95Ms).to.be.lessThan(5_000);
			expect(result.fileId).to.be.a('string').and.not.be.empty;
			cy.task('writeEvidence', {
				fileName: 'cypress-transcript-performance.json',
				value: result,
			});
		});
	});
});
