import { expect } from 'chai';
import supertest from 'supertest';

import { adminPassword, adminUsername, password } from '../../../data/user';
import {
	Actor,
	GeneratedTranscript,
	RequestPdfTranscript,
	ResponseStatus,
	UseRocketChatApi,
} from './support/requestPdfTranscript.screenplay';

type Credentials = {
	'X-Auth-Token': string;
	'X-User-Id': string;
};

type Visitor = {
	token: string;
};

const baseUrl = process.env.TEST_API_URL || 'http://localhost:3000';
const request = supertest(baseUrl);
const api = (path: string) => `/api/v1/${path}`;
const rocketChatApi = new UseRocketChatApi(request, api);

const login = async (username: string, userPassword: string): Promise<Credentials> => {
	const response = await request.post(api('login')).send({ user: username, password: userPassword }).expect(200);

	return {
		'X-Auth-Token': response.body.data.authToken,
		'X-User-Id': response.body.data.userId,
	};
};

const createVisitor = async (credentials: Credentials): Promise<Visitor> => {
	const token = `validation-transcript-${Date.now()}-${Math.random()}`;
	const response = await request
		.post(api('livechat/visitor'))
		.set(credentials)
		.send({
			visitor: {
				name: 'Validation Transcript Visitor',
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

const closeRoom = async (credentials: Credentials, roomId: string): Promise<void> => {
	await request
		.post(api('livechat/room.closeByUser'))
		.set(credentials)
		.send({ rid: roomId, comment: 'Validation transcript cleanup' })
		.expect(200);
};

const deleteVisitor = async (visitor: Visitor): Promise<void> => {
	await request.delete(api(`livechat/visitor/${visitor.token}`));
};

describe('POST /api/v1/omnichannel/:rid/request-transcript - validation', () => {
	let adminCredentials: Credentials;
	let adminActor: Actor;
	let transcriptRoomId: string;
	let transcriptVisitor: Visitor;

	before(async () => {
		adminCredentials = await login(adminUsername, adminPassword);
		adminActor = new Actor('Omnichannel administrator', rocketChatApi);

		await request.post(api('settings/Livechat_enabled')).set(adminCredentials).send({ value: true }).expect(200);
		await request.post(api('settings/Livechat_Routing_Method')).set(adminCredentials).send({ value: 'Manual_Selection' }).expect(200);

		const agentResponse = await request.post(api('livechat/users/agent')).set(adminCredentials).send({ username: adminUsername });

		expect([200, 400]).to.include(agentResponse.status);

		await request.post(api('users.setStatus')).set(adminCredentials).send({ message: '', status: 'online' }).expect(200);
		await request.post(api('livechat/agent.status')).set(adminCredentials).send({ status: 'available' }).expect(200);
	});

	after(async () => {
		if (transcriptVisitor) {
			await deleteVisitor(transcriptVisitor);
		}
	});

	it('E2E-OTP-01 N1: rejects a request without authentication', async () => {
		const anonymousActor = new Actor('Anonymous requester', rocketChatApi);
		await anonymousActor.attemptsTo(RequestPdfTranscript.for('unknown'));
		expect(await anonymousActor.asks(new ResponseStatus())).to.equal(401);
	});

	it('E2E-OTP-02 N2: rejects a user without request-pdf-transcript permission', async () => {
		const username = `validation.user.${Date.now()}`;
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

		try {
			const userCredentials = await login(username, password);
			const regularUser = new Actor('User without transcript permission', rocketChatApi);
			await regularUser.attemptsTo(RequestPdfTranscript.for('unknown', userCredentials));
			expect(await regularUser.asks(new ResponseStatus())).to.equal(403);
		} finally {
			await request.post(api('users.delete')).set(adminCredentials).send({ userId: createResponse.body.user._id }).expect(200);
		}
	});

	it('E2E-OTP-03 N3-N4: rejects an unknown room', async () => {
		await adminActor.attemptsTo(RequestPdfTranscript.for('unknown', adminCredentials));
		expect(await adminActor.asks(new ResponseStatus())).to.equal(400);
	});

	it('E2E-OTP-04 N5-N6: rejects an open omnichannel room', async () => {
		const visitor = await createVisitor(adminCredentials);
		const roomId = await createRoom(adminCredentials, visitor);

		try {
			await adminActor.attemptsTo(RequestPdfTranscript.for(roomId, adminCredentials));
			expect(await adminActor.asks(new ResponseStatus())).to.equal(400);
		} finally {
			await closeRoom(adminCredentials, roomId);
			await deleteVisitor(visitor);
		}
	});

	it('E2E-OTP-05 N7-N11: queues and generates the PDF transcript for a closed served room', async () => {
		transcriptVisitor = await createVisitor(adminCredentials);
		transcriptRoomId = await createRoom(adminCredentials, transcriptVisitor);

		const inquiryResponse = await request
			.get(api('livechat/inquiries.getOne'))
			.set(adminCredentials)
			.query({ roomId: transcriptRoomId })
			.expect(200);

		await request
			.post(api('livechat/inquiries.take'))
			.set(adminCredentials)
			.send({
				userId: adminCredentials['X-User-Id'],
				inquiryId: inquiryResponse.body.inquiry._id,
			})
			.expect(200);

		await request
			.post(api('livechat/message'))
			.set(adminCredentials)
			.send({
				rid: transcriptRoomId,
				msg: 'Message included in the validation transcript',
				token: transcriptVisitor.token,
			})
			.expect(200);

		await closeRoom(adminCredentials, transcriptRoomId);
		await adminActor.attemptsTo(RequestPdfTranscript.for(transcriptRoomId, adminCredentials));
		expect(await adminActor.asks(new ResponseStatus())).to.equal(200);

		expect(await adminActor.asks(GeneratedTranscript.for(transcriptRoomId, adminCredentials))).to.be.a('string').and.not.be.empty;
	});

	it('E2E-OTP-06 N8-N12: accepts an idempotent request when the transcript already exists', async () => {
		await adminActor.attemptsTo(RequestPdfTranscript.for(transcriptRoomId, adminCredentials));
		expect(await adminActor.asks(new ResponseStatus())).to.equal(200);
	});
});
