const validationConfig = require('./scripts/validation/cypress/cypress.config.cjs');

export default {
	...validationConfig,
	e2e: {
		...validationConfig.e2e,
		specPattern: [
			'scripts/validation/cypress/cypress/e2e/**/*.cy.js',
			'scripts/validation/cypress/cypress/e2e/**/*.feature',
		],
		supportFile: 'scripts/validation/cypress/cypress/support/e2e.js',
	},
	screenshotsFolder: 'scripts/validation/cypress/artifacts/screenshots',
	downloadsFolder: 'scripts/validation/cypress/artifacts/downloads',
};
