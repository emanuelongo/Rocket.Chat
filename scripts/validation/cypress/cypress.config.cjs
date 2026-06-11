const fs = require('node:fs');
const path = require('node:path');

const createBundler = require('@bahmutov/cypress-esbuild-preprocessor');
const { addCucumberPreprocessorPlugin } = require('@badeball/cypress-cucumber-preprocessor');
const { createEsbuildPlugin } = require('@badeball/cypress-cucumber-preprocessor/esbuild');
const { defineConfig } = require('cypress');
const pixelmatch = require('pixelmatch');
const { PNG } = require('pngjs');

const {
	cleanupUser,
	cleanupVisitor,
	ensureAdminEnvironment,
	login,
	prepareClosedRoom,
	prepareOpenRoom,
	runPerformanceScenario,
	waitForPdf,
} = require('./lib/rocketchat-api.cjs');

const repositoryRoot = path.resolve(__dirname, '..', '..', '..');
const evidenceDirectory = path.join(repositoryRoot, 'docs', 'validation', 'evidence');
const screenshotsDirectory = path.join(__dirname, 'artifacts', 'screenshots');
const snapshotsDirectory = path.join(__dirname, 'snapshots');

const findLatestFile = (directory, fileName) => {
	if (!fs.existsSync(directory)) {
		return undefined;
	}

	const matches = [];
	const visit = (currentDirectory) => {
		for (const entry of fs.readdirSync(currentDirectory, { withFileTypes: true })) {
			const entryPath = path.join(currentDirectory, entry.name);
			if (entry.isDirectory()) {
				visit(entryPath);
			} else if (entry.name === fileName) {
				matches.push({ path: entryPath, modifiedAt: fs.statSync(entryPath).mtimeMs });
			}
		}
	};

	visit(directory);
	return matches.sort((left, right) => right.modifiedAt - left.modifiedAt)[0]?.path;
};

module.exports = defineConfig({
	e2e: {
		baseUrl: process.env.CYPRESS_BASE_URL || 'http://127.0.0.1:3000',
		specPattern: ['cypress/e2e/**/*.cy.js', 'cypress/e2e/**/*.feature'],
		supportFile: 'cypress/support/e2e.js',
		testIsolation: true,
		defaultCommandTimeout: 60_000,
		requestTimeout: 60_000,
		responseTimeout: 120_000,
		pageLoadTimeout: 180_000,
		viewportWidth: 1280,
		viewportHeight: 720,
		video: false,
		screenshotOnRunFailure: true,
		async setupNodeEvents(on, config) {
			await addCucumberPreprocessorPlugin(on, config);
			on(
				'file:preprocessor',
				createBundler({
					plugins: [createEsbuildPlugin(config)],
				}),
			);
			on('task', {
				cleanupUser,
				cleanupVisitor,
				ensureAdminEnvironment,
				login,
				prepareClosedRoom,
				prepareOpenRoom,
				runPerformanceScenario,
				waitForPdf,
				writeEvidence({ fileName, value }) {
					fs.mkdirSync(evidenceDirectory, { recursive: true });
					fs.writeFileSync(path.join(evidenceDirectory, fileName), JSON.stringify(value, null, 2));
					return null;
				},
				compareScreenshot({ screenshotName, baselineName, maxDiffRatio = 0.05 }) {
					const actualPath = findLatestFile(screenshotsDirectory, `${screenshotName}.png`);
					if (!actualPath) {
						throw new Error(`Cypress screenshot ${screenshotName}.png was not found.`);
					}

					fs.mkdirSync(evidenceDirectory, { recursive: true });
					fs.copyFileSync(actualPath, path.join(evidenceDirectory, 'cypress-transcript-pdf.png'));
					fs.mkdirSync(snapshotsDirectory, { recursive: true });
					const baselinePath = path.join(snapshotsDirectory, `${baselineName}.png`);
					const updateSnapshots = process.env.UPDATE_CYPRESS_SNAPSHOTS === 'true';

					if (updateSnapshots || !fs.existsSync(baselinePath)) {
						fs.copyFileSync(actualPath, baselinePath);
						const result = { baselineCreated: true, diffRatio: 0, maxDiffRatio, actualPath, baselinePath };
						fs.writeFileSync(
							path.join(evidenceDirectory, 'cypress-transcript-visual-regression.json'),
							JSON.stringify({ generatedAt: new Date().toISOString(), ...result }, null, 2),
						);
						return result;
					}

					const actual = PNG.sync.read(fs.readFileSync(actualPath));
					const baseline = PNG.sync.read(fs.readFileSync(baselinePath));
					if (actual.width !== baseline.width || actual.height !== baseline.height) {
						throw new Error(
							`Visual regression dimensions changed from ${baseline.width}x${baseline.height} to ${actual.width}x${actual.height}.`,
						);
					}

					const diff = new PNG({ width: actual.width, height: actual.height });
					const differentPixels = pixelmatch(actual.data, baseline.data, diff.data, actual.width, actual.height, {
						threshold: 0.15,
					});
					const diffRatio = differentPixels / (actual.width * actual.height);
					const diffPath = path.join(evidenceDirectory, 'cypress-transcript-visual-diff.png');
					fs.writeFileSync(diffPath, PNG.sync.write(diff));

					const result = { baselineCreated: false, diffRatio, maxDiffRatio, actualPath, baselinePath, diffPath };
					fs.writeFileSync(
						path.join(evidenceDirectory, 'cypress-transcript-visual-regression.json'),
						JSON.stringify({ generatedAt: new Date().toISOString(), ...result }, null, 2),
					);

					if (diffRatio > maxDiffRatio) {
						throw new Error(`Visual regression difference ${diffRatio.toFixed(4)} exceeds ${maxDiffRatio}.`);
					}

					return result;
				},
			});

			return config;
		},
	},
	screenshotsFolder: 'artifacts/screenshots',
	downloadsFolder: 'artifacts/downloads',
});
