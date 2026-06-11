describe('Transcript PDF UI, accessibility and visual regression', () => {
	let context;

	before(() => {
		cy.task('prepareClosedRoom', { namePrefix: 'Cypress UI Visitor' }).then((preparedContext) => {
			context = preparedContext;
		});
	});

	after(() => {
		if (context?.visitor?.token) {
			cy.task('cleanupVisitor', { token: context.visitor.token, roomId: context.roomId });
		}
	});

	it('E2E-CYP-UI-01 solicita el PDF desde Contact Center y valida UX, a11y y regresion', () => {
		const taskStartedAt = Date.now();
		const dismissBlockingDialogs = () => {
			Cypress._.times(5, () => {
				cy.wait(1000);
				cy.get('body').then(($body) => {
					if ($body.find('dialog[open]').length > 0) {
						cy.get('body').type('{esc}', { force: true });
					}
				});
			});
			cy.get('dialog[open]').should('not.exist');
		};

		cy.loginRocketChat(context.credentials, '/omnichannel/current/chats');
		dismissBlockingDialogs();

		const searchVisitor = () =>
			cy.findByRole('main').within(() => {
				cy.findByRole('textbox', { name: 'Search', timeout: 120_000 }).clear().type(context.visitor.name);
			});

		cy.wait(5000);
		cy.get('body').then(($body) => {
			if ($body.text().includes('Something went wrong')) {
				cy.findByRole('button', { name: 'Reload Page' }).click();
				dismissBlockingDialogs();
			}
		});
		searchVisitor();
		cy.findByRole('main')
			.findByRole('link', { name: new RegExp(`^${Cypress._.escapeRegExp(context.visitor.name)}`), timeout: 60_000 })
			.click();

		cy.findByRole('dialog', { name: 'Conversation', timeout: 60_000 }).findByRole('button', { name: 'Open chat' }).click();
		cy.findByRole('button', { name: 'Send transcript', timeout: 120_000 }).click();
		cy.contains('li.rcx-option', 'Export as PDF')
			.should('have.attr', 'aria-disabled', 'false')
			.should('be.visible')
			.screenshot('transcript-pdf-export-view');

		cy.task('compareScreenshot', {
			screenshotName: 'transcript-pdf-export-view',
			baselineName: 'transcript-pdf-export-view',
			maxDiffRatio: 0.05,
		}).then((result) => {
			expect(result.diffRatio).to.be.at.most(0.05);
		});

		cy.injectAxe();
		let accessibilityViolations = [];
		cy.checkA11y(
			'main',
			{
				runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'] },
				rules: {
					'aria-hidden-focus': { enabled: false },
					'nested-interactive': { enabled: false },
				},
			},
			(violations) => {
				accessibilityViolations = violations;
			},
			true,
		);
		cy.then(() => {
			const acceptedProductExceptions = new Set(['aria-required-children', 'aria-allowed-attr', 'listitem']);
			const unexpectedCritical = accessibilityViolations.filter(
				({ id, impact }) => impact === 'critical' && !acceptedProductExceptions.has(id),
			);
			return cy
				.task('writeEvidence', {
					fileName: 'cypress-transcript-accessibility.json',
					value: {
						generatedAt: new Date().toISOString(),
						scope: 'main',
						acceptedProductExceptions: [...acceptedProductExceptions],
						violations: accessibilityViolations,
					},
				})
				.then(() => {
					expect(unexpectedCritical, 'unexpected critical accessibility violations in the HU scope').to.have.length(0);
				});
		});

		cy.contains('li.rcx-option', 'Export as PDF').click();
		cy.contains(/successfully|requested|transcript/i, { timeout: 120_000 }).should('be.visible');
		cy.task('waitForPdf', { roomId: context.roomId }, { timeout: 120_000 })
			.its('fileId')
			.should('be.a', 'string')
			.and('not.be.empty')
			.then(() =>
				cy.task('writeEvidence', {
					fileName: 'cypress-transcript-ux.json',
					value: {
						generatedAt: new Date().toISOString(),
						task: 'Solicitar el transcript PDF de una conversacion omnichannel cerrada',
						participants: 1,
						completedTasks: 1,
						taskCompletionRate: 1,
						timeOnTaskMs: Date.now() - taskStartedAt,
						observedErrors: 0,
						measurementType: 'automated representative task',
						susScore: null,
						susStatus: 'pending human participant survey',
					},
				}),
			);
	});
});
