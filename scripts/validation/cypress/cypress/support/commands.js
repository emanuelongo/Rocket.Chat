Cypress.Commands.add('apiRequest', ({ method = 'GET', endpoint, credentials, body, failOnStatusCode = true }) =>
	cy.request({
		method,
		url: `/api/v1/${endpoint}`,
		headers: credentials
			? {
					'X-Auth-Token': credentials.authToken,
					'X-User-Id': credentials.userId,
				}
			: undefined,
		body,
		failOnStatusCode,
	}),
);

Cypress.Commands.add('loginRocketChat', (credentials, path = '/') => {
	cy.setCookie('rc_uid', credentials.userId);
	cy.setCookie('rc_token', credentials.authToken);
	cy.visit(path, {
		onBeforeLoad(window) {
			window.localStorage.setItem('userLanguage', 'en-US');
			window.localStorage.setItem('Meteor.loginToken', credentials.authToken);
			window.localStorage.setItem('Meteor.loginTokenExpires', new Date(Date.now() + 86_400_000).toISOString());
			window.localStorage.setItem('Meteor.userId', credentials.userId);
		},
	});
	cy.get('#main-content', { timeout: 180_000 }).should('be.visible');
});
