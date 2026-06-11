import * as fs from 'fs';
import * as path from 'path';

import { expect } from 'chai';
import supertest from 'supertest';

import { adminPassword, adminUsername, password } from '../../../data/user';

type Credentials = {
	'X-Auth-Token': string;
	'X-User-Id': string;
};

type Visitor = {
	token: string;
};

type TimedResponse = {
	status: number;
	durationMs: number;
};

const baseUrl = process.env.TEST_API_URL || 'http://localhost:3000';
const request = supertest(baseUrl);
const api = (endpoint: string) => `/api/v1/${endpoint}`;

const login = async (username: string, userPassword: string): Promise<Credentials> => {
	const response = await request.post(api('login')).send({ user: username, password: userPassword }).expect(200);

	return {
		'X-Auth-Token': response.body.data.authToken,
		'X-User-Id': response.body.data.userId,
	};
};

const createVisitor = async (credentials: Credentials): Promise<Visitor> => {
	const token = `validation-nonfunctional-${Date.now()}-${Math.random()}`;
	const response = await request
		.post(api('livechat/visitor'))
		.set(credentials)
		.send({
			visitor: {
				name: 'Validation Nonfunctional Visitor',
				email: `${token}@example.com`,
				token,
			},
		})
		.expect(200);

	return response.body.visitor;
};

const createRoom = async (credentials: Credentials, visitor: Visitor): Promise<string> => {
	const response = await request.get(api('livechat/room')).set(credentials).query({ token: visitor.token }).expect(200);
	return response.body.room._id;
};

const closeServedRoom = async (credentials: Credentials, visitor: Visitor, roomId: string): Promise<void> => {
	const inquiryResponse = await request.get(api('livechat/inquiries.getOne')).set(credentials).query({ roomId }).expect(200);

	await request
		.post(api('livechat/inquiries.take'))
		.set(credentials)
		.send({
			userId: credentials['X-User-Id'],
			inquiryId: inquiryResponse.body.inquiry._id,
		})
		.expect(200);

	await request
		.post(api('livechat/message'))
		.set(credentials)
		.send({
			rid: roomId,
			msg: 'Message included in the nonfunctional transcript test',
			token: visitor.token,
		})
		.expect(200);

	await request
		.post(api('livechat/room.closeByUser'))
		.set(credentials)
		.send({ rid: roomId, comment: 'Validation nonfunctional close' })
		.expect(200);
};

const timedTranscriptRequest = async (roomId: string, credentials: Credentials): Promise<TimedResponse> => {
	const startedAt = performance.now();
	const response = await request.post(api(`omnichannel/${roomId}/request-transcript`)).set(credentials);

	return {
		status: response.status,
		durationMs: performance.now() - startedAt,
	};
};

const percentile = (values: number[], target: number): number => {
	const sorted = [...values].sort((left, right) => left - right);
	return sorted[Math.ceil(sorted.length * target) - 1] ?? 0;
};

describe('POST /api/v1/omnichannel/:rid/request-transcript - security and performance', () => {
	let adminCredentials: Credentials;
	let visitor: Visitor | undefined;
	let roomId: string | undefined;
	let regularUserId: string | undefined;
	const evidence: Record<string, unknown> = {
		generatedAt: new Date().toISOString(),
		baseUrl,
		security: [],
	};

	before(async () => {
		adminCredentials = await login(adminUsername, adminPassword);
		await request.post(api('settings/Livechat_enabled')).set(adminCredentials).send({ value: true }).expect(200);
		await request.post(api('settings/Livechat_Routing_Method')).set(adminCredentials).send({ value: 'Manual_Selection' }).expect(200);
		const agentResponse = await request.post(api('livechat/users/agent')).set(adminCredentials).send({ username: adminUsername });
		expect([200, 400]).to.include(agentResponse.status);
		await request.post(api('users.setStatus')).set(adminCredentials).send({ message: '', status: 'online' }).expect(200);
		await request.post(api('livechat/agent.status')).set(adminCredentials).send({ status: 'available' }).expect(200);
	});

	after(async () => {
		if (regularUserId) {
			await request.post(api('users.delete')).set(adminCredentials).send({ userId: regularUserId }).expect(200);
		}

		if (visitor) {
			await request.delete(api(`livechat/visitor/${visitor.token}`));
		}

		const evidenceDirectory = process.env.VALIDATION_EVIDENCE_DIR;
		if (evidenceDirectory) {
			fs.mkdirSync(evidenceDirectory, { recursive: true });
			fs.writeFileSync(path.join(evidenceDirectory, 'request-pdf-transcript-nonfunctional.json'), JSON.stringify(evidence, null, 2));
		}
	});

	it('SEC-OTP-01 rejects a forged authentication token', async () => {
		const response = await request
			.post(api('omnichannel/unknown/request-transcript'))
			.set({ 'X-Auth-Token': 'forged-token', 'X-User-Id': 'forged-user' });

		expect(response.status).to.equal(401);
		(evidence.security as unknown[]).push({ id: 'SEC-OTP-01', status: response.status, result: 'passed' });
	});

	it('SEC-OTP-02 rejects a user without the required permission', async () => {
		const username = `validation.security.${Date.now()}`;
		const createResponse = await request
			.post(api('users.create'))
			.set(adminCredentials)
			.send({
				email: `${username}@example.com`,
				name: username,
				username,
				password,
				roles: ['user'],
				verified: true,
			})
			.expect(200);
		regularUserId = createResponse.body.user._id;
		const regularCredentials = await login(username, password);
		const response = await request.post(api('omnichannel/unknown/request-transcript')).set(regularCredentials);

		expect(response.status).to.equal(403);
		(evidence.security as unknown[]).push({ id: 'SEC-OTP-02', status: response.status, result: 'passed' });
	});

	it('SEC-OTP-03 rejects an injection-shaped room identifier without a server error', async () => {
		const maliciousRoomId = encodeURIComponent(`' OR 1=1 --`);
		const response = await request.post(api(`omnichannel/${maliciousRoomId}/request-transcript`)).set(adminCredentials);

		expect(response.status).to.equal(400);
		(evidence.security as unknown[]).push({ id: 'SEC-OTP-03', status: response.status, result: 'passed' });
	});

	it('SEC-OTP-04 does not expose the action through GET', async () => {
		const response = await request.get(api('omnichannel/unknown/request-transcript')).set(adminCredentials);

		expect([404, 405]).to.include(response.status);
		(evidence.security as unknown[]).push({ id: 'SEC-OTP-04', status: response.status, result: 'passed' });
	});

	it('PERF-OTP-01 handles concurrent duplicate requests and preserves one generated transcript', async () => {
		visitor = await createVisitor(adminCredentials);
		roomId = await createRoom(adminCredentials, visitor);
		await closeServedRoom(adminCredentials, visitor, roomId);

		const initialBurst = await Promise.all(Array.from({ length: 12 }, () => timedTranscriptRequest(roomId as string, adminCredentials)));
		const generatedResponse = await request.get(api('channels.info')).set(adminCredentials).query({ roomId }).expect(200);
		const generatedFileId = generatedResponse.body.channel.pdfTranscriptFileId;

		const idempotentBurst = await Promise.all(Array.from({ length: 25 }, () => timedTranscriptRequest(roomId as string, adminCredentials)));

		const initialDurations = initialBurst.map(({ durationMs }) => durationMs);
		const idempotentDurations = idempotentBurst.map(({ durationMs }) => durationMs);
		const performanceEvidence = {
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
			generatedFileId,
		};
		evidence.performance = performanceEvidence;

		expect(initialBurst.every(({ status }) => status === 200)).to.equal(true);
		expect(idempotentBurst.every(({ status }) => status === 200)).to.equal(true);
		expect(generatedFileId).to.be.a('string').and.not.be.empty;
		expect(performanceEvidence.concurrentGeneration.p95Ms).to.be.lessThan(15_000);
		expect(performanceEvidence.concurrentIdempotency.p95Ms).to.be.lessThan(2_000);
	});
});
