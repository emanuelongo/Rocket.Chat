const baseUrl = process.env.CYPRESS_BASE_URL || 'http://127.0.0.1:3000';
const adminUsername = 'rocketchat.internal.admin.test';
const adminPassword = adminUsername;
const regularUserPassword = 'R0ck3t.ch@tP@ssw0rd1234.!';
let cachedAdminCredentials;
let adminEnvironmentReady = false;

const apiUrl = (endpoint) => `${baseUrl}/api/v1/${endpoint}`;

const request = async (endpoint, { method = 'GET', credentials, body, query } = {}) => {
	const url = new URL(apiUrl(endpoint));
	for (const [key, value] of Object.entries(query || {})) {
		url.searchParams.set(key, value);
	}

	const response = await fetch(url, {
		method,
		headers: {
			...(body ? { 'Content-Type': 'application/json' } : {}),
			...(credentials
				? {
						'X-Auth-Token': credentials.authToken,
						'X-User-Id': credentials.userId,
					}
				: {}),
		},
		body: body ? JSON.stringify(body) : undefined,
	});
	const text = await response.text();
	let responseBody;
	try {
		responseBody = text ? JSON.parse(text) : undefined;
	} catch {
		responseBody = text;
	}

	return { status: response.status, body: responseBody };
};

const assertStatus = (response, expected, operation) => {
	const accepted = Array.isArray(expected) ? expected : [expected];
	if (!accepted.includes(response.status)) {
		throw new Error(`${operation} returned ${response.status}: ${JSON.stringify(response.body)}`);
	}
	return response;
};

const login = async ({ username = adminUsername, password = adminPassword } = {}) => {
	const response = assertStatus(
		await request('login', { method: 'POST', body: { user: username, password } }),
		200,
		`Login for ${username}`,
	);
	return {
		authToken: response.body.data.authToken,
		userId: response.body.data.userId,
		username,
	};
};

const ensureAdminEnvironment = async () => {
	const credentials = cachedAdminCredentials || (await login());
	cachedAdminCredentials = credentials;
	if (adminEnvironmentReady) {
		return credentials;
	}

	assertStatus(
		await request('settings/API_Enable_Rate_Limiter_Dev', { method: 'POST', credentials, body: { value: false } }),
		200,
		'Disable development API rate limiter',
	);
	assertStatus(
		await request('settings/Livechat_enabled', { method: 'POST', credentials, body: { value: true } }),
		200,
		'Enable Omnichannel',
	);
	assertStatus(
		await request('settings/Livechat_Routing_Method', {
			method: 'POST',
			credentials,
			body: { value: 'Manual_Selection' },
		}),
		200,
		'Set manual routing',
	);
	assertStatus(
		await request('livechat/users/agent', { method: 'POST', credentials, body: { username: adminUsername } }),
		[200, 400],
		'Register validation agent',
	);
	assertStatus(
		await request('users.setStatus', { method: 'POST', credentials, body: { message: '', status: 'online' } }),
		200,
		'Set user online',
	);
	assertStatus(
		await request('livechat/agent.status', { method: 'POST', credentials, body: { status: 'available' } }),
		200,
		'Set agent available',
	);
	adminEnvironmentReady = true;
	return credentials;
};

const createVisitor = async (credentials, namePrefix) => {
	const unique = `${Date.now()}-${Math.round(Math.random() * 1_000_000)}`;
	const token = `cypress-transcript-${unique}`;
	const name = `${namePrefix} ${unique}`;
	const response = assertStatus(
		await request('livechat/visitor', {
			method: 'POST',
			credentials,
			body: { visitor: { name, email: `${token}@example.com`, token } },
		}),
		200,
		'Create visitor',
	);
	return { ...response.body.visitor, name, token };
};

const createRoom = async (credentials, visitor) => {
	const response = assertStatus(await request('livechat/room', { credentials, query: { token: visitor.token } }), 200, 'Create room');
	return response.body.room._id;
};

const takeRoom = async (credentials, roomId) => {
	const inquiry = assertStatus(await request('livechat/inquiries.getOne', { credentials, query: { roomId } }), 200, 'Load inquiry');
	assertStatus(
		await request('livechat/inquiries.take', {
			method: 'POST',
			credentials,
			body: { userId: credentials.userId, inquiryId: inquiry.body.inquiry._id },
		}),
		200,
		'Take inquiry',
	);
};

const addMessage = async (credentials, visitor, roomId) => {
	assertStatus(
		await request('livechat/message', {
			method: 'POST',
			credentials,
			body: { rid: roomId, msg: 'Cypress transcript validation message', token: visitor.token },
		}),
		200,
		'Add livechat message',
	);
};

const closeRoom = async (credentials, roomId) => {
	assertStatus(
		await request('livechat/room.closeByUser', {
			method: 'POST',
			credentials,
			body: { rid: roomId, comment: 'Cypress transcript validation close' },
		}),
		200,
		'Close room',
	);
};

const prepareOpenRoom = async ({ namePrefix = 'Cypress Open Visitor' } = {}) => {
	const credentials = await ensureAdminEnvironment();
	const visitor = await createVisitor(credentials, namePrefix);
	const roomId = await createRoom(credentials, visitor);
	return { credentials, visitor, roomId };
};

const prepareClosedRoom = async ({ namePrefix = 'Cypress Closed Visitor' } = {}) => {
	const context = await prepareOpenRoom({ namePrefix });
	await takeRoom(context.credentials, context.roomId);
	await addMessage(context.credentials, context.visitor, context.roomId);
	await closeRoom(context.credentials, context.roomId);
	return context;
};

const cleanupVisitor = async ({ token, roomId }) => {
	if (!token) {
		return null;
	}
	const credentials = await login();
	if (roomId) {
		await request('livechat/room.closeByUser', {
			method: 'POST',
			credentials,
			body: { rid: roomId, comment: 'Cypress transcript validation cleanup' },
		});
		await request('livechat/room.close', {
			method: 'POST',
			credentials,
			body: { rid: roomId, token },
		});
	}
	await request(`livechat/visitor/${token}`, { method: 'DELETE', credentials });
	return null;
};

const cleanupUser = async ({ userId }) => {
	if (!userId) {
		return null;
	}
	const credentials = await login();
	await request('users.delete', { method: 'POST', credentials, body: { userId } });
	return null;
};

const waitForPdf = async ({ roomId, timeoutMs = 60_000 }) => {
	const credentials = await login();
	const deadline = Date.now() + timeoutMs;
	while (Date.now() < deadline) {
		const response = await request('channels.info', { credentials, query: { roomId } });
		const fileId = response.body?.channel?.pdfTranscriptFileId;
		if (typeof fileId === 'string' && fileId) {
			return { fileId };
		}
		await new Promise((resolve) => setTimeout(resolve, 500));
	}
	throw new Error(`PDF transcript was not generated for ${roomId} within ${timeoutMs} ms.`);
};

const percentile = (values, target) => {
	const sorted = [...values].sort((left, right) => left - right);
	return sorted[Math.ceil(sorted.length * target) - 1] || 0;
};

const timedTranscriptRequest = async (roomId, credentials) => {
	const startedAt = performance.now();
	const response = await request(`omnichannel/${roomId}/request-transcript`, { method: 'POST', credentials });
	return { status: response.status, durationMs: performance.now() - startedAt };
};

const runPerformanceScenario = async () => {
	const context = await prepareClosedRoom({ namePrefix: 'Cypress Performance Visitor' });
	try {
		const initialBurst = await Promise.all(Array.from({ length: 12 }, () => timedTranscriptRequest(context.roomId, context.credentials)));
		const generated = await waitForPdf({ roomId: context.roomId });
		const idempotentBurst = await Promise.all(
			Array.from({ length: 25 }, () => timedTranscriptRequest(context.roomId, context.credentials)),
		);
		const initialDurations = initialBurst.map(({ durationMs }) => durationMs);
		const idempotentDurations = idempotentBurst.map(({ durationMs }) => durationMs);
		return {
			generatedAt: new Date().toISOString(),
			roomId: context.roomId,
			fileId: generated.fileId,
			thresholds: {
				concurrentGenerationP95Ms: 15_000,
				concurrentIdempotencyP95Ms: 5_000,
				requiredSuccessRate: 1,
			},
			concurrentGeneration: {
				requests: initialBurst.length,
				successRate: initialBurst.filter(({ status }) => status === 200).length / initialBurst.length,
				medianMs: percentile(initialDurations, 0.5),
				p95Ms: percentile(initialDurations, 0.95),
			},
			concurrentIdempotency: {
				requests: idempotentBurst.length,
				successRate: idempotentBurst.filter(({ status }) => status === 200).length / idempotentBurst.length,
				medianMs: percentile(idempotentDurations, 0.5),
				p95Ms: percentile(idempotentDurations, 0.95),
			},
		};
	} finally {
		await cleanupVisitor({ token: context.visitor.token, roomId: context.roomId });
	}
};

module.exports = {
	adminPassword,
	adminUsername,
	cleanupUser,
	cleanupVisitor,
	ensureAdminEnvironment,
	login,
	prepareClosedRoom,
	prepareOpenRoom,
	regularUserPassword,
	runPerformanceScenario,
	waitForPdf,
};
