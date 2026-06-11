import 'cypress-axe';
import '@testing-library/cypress/add-commands';

import './commands';

Cypress.on('uncaught:exception', (error) => {
	if (
		error.message.includes('Cannot convert undefined or null to object') ||
		error.message === 'Failed to fetch' ||
		error.message.includes('The play() request was interrupted by a new load request')
	) {
		return false;
	}

	return true;
});
