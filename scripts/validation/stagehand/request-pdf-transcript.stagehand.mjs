import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));
const repositoryRoot = path.resolve(scriptDirectory, '..', '..', '..');
const runtimeRoot = path.join(repositoryRoot, '.runtime', 'stagehand');
const runtimeRequire = createRequire(path.join(runtimeRoot, 'package.json'));
const { Stagehand } = runtimeRequire('@browserbasehq/stagehand');
const { z } = runtimeRequire('zod');

const baseUrl = process.env.ROCKETCHAT_URL || 'http://localhost:3000';
const evidenceDirectory =
	process.env.VALIDATION_EVIDENCE_DIR || path.join(repositoryRoot, 'docs', 'validation', 'evidence');

const stagehand = new Stagehand({
	env: 'LOCAL',
	model: {
		modelName: 'ollama/deepseek-qwen2.5:3b',
		baseURL: 'http://127.0.0.1:11434/api',
	},
	systemPrompt: 'Return only the structured JSON requested by Stagehand. Do not add explanations or Markdown.',
	defaultModelConfig: {
		temperature: 0,
	},
	domSettleTimeoutMs: 5000,
	localBrowserLaunchOptions: {
		executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
		headless: true,
		ignoreHTTPSErrors: true,
	},
	verbose: 1,
	disablePino: true,
});

try {
	await stagehand.init();
	const page = stagehand.context.pages()[0];
	await page.goto(`${baseUrl}/login`);
	await page.waitForTimeout(8000);

	const observedControls = await stagehand.observe(
		'Return only the username or email input as one clickable element. Use method "click" and arguments [].',
	);
	const usernameControl = observedControls.find((control) => /username|email/i.test(control.description));
	if (!usernameControl) {
		throw new Error('Stagehand did not identify the username or email control');
	}
	const action = await stagehand.act({
		...usernameControl,
		description: 'Focus the username or email input',
		method: 'click',
		arguments: [],
	});
	const extracted = await stagehand.extract(
		'Extract the visible page heading and the label of the primary login button',
		z.object({
			heading: z.string(),
			primaryButton: z.string(),
		}),
	);

	if (!observedControls.length) {
		throw new Error('Stagehand did not observe any login controls');
	}
	if (!action.success) {
		throw new Error(`Stagehand act() failed: ${action.message}`);
	}
	if (!/login/i.test(extracted.primaryButton)) {
		throw new Error(`Unexpected primary button extracted by Stagehand: ${extracted.primaryButton}`);
	}

	fs.mkdirSync(evidenceDirectory, { recursive: true });
	fs.writeFileSync(
		path.join(evidenceDirectory, 'stagehand-transcript-validation.json'),
		JSON.stringify(
			{
				generatedAt: new Date().toISOString(),
				model: 'ollama/deepseek-qwen2.5:3b',
				baseUrl,
				observe: observedControls,
				act: action,
				extract: extracted,
				result: 'passed',
			},
			null,
			2,
		),
	);

	console.log('Stagehand observe(), act() and extract() passed.');
} finally {
	await stagehand.close();
}
