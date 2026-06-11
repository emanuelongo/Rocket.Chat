import { expect } from 'chai';
import { describe, it } from 'mocha';
import proxyquire from 'proxyquire';
import sinon from 'sinon';

describe('request PDF transcript route registration', () => {
	it('should wire the route handler to the room model, authorization and use case', async () => {
		// Arrange
		const room = { _id: 'roomId', open: false, v: { _id: 'visitorId' }, t: 'l' };
		const findOneById = sinon.stub().resolves(room);
		const canAccessRoomAsync = sinon.stub().resolves(true);
		const requestPdfTranscript = sinon.stub().resolves();
		const success = sinon.stub().returns({ success: true });
		let post: ((this: { urlParams: { rid: string }; userId: string }) => Promise<unknown>) | undefined;
		const addRoute = sinon.stub().callsFake((_route, _config, handlers) => {
			post = handlers.post;
		});

		proxyquire.noCallThru().load('../../../../../ee/app/livechat-enterprise/server/api/transcript.ts', {
			'@rocket.chat/models': {
				LivechatRooms: { findOneById },
			},
			'../../../../../app/api/server': {
				API: { v1: { addRoute, success } },
			},
			'../../../../../app/authorization/server/functions/canAccessRoom': {
				canAccessRoomAsync,
			},
			'../lib/requestPdfTranscript': {
				requestPdfTranscript,
			},
		});

		expect(post).to.be.a('function');
		const context = {
			urlParams: { rid: room._id },
			userId: 'userId',
		};

		// Act
		const result = await post?.call(context);

		// Assert
		expect(addRoute.calledOnce).to.be.true;
		expect(findOneById.calledOnce).to.be.true;
		expect(canAccessRoomAsync.calledOnceWithExactly(room, { _id: context.userId })).to.be.true;
		expect(requestPdfTranscript.calledOnceWithExactly(room, context.userId)).to.be.true;
		expect(success.calledOnce).to.be.true;
		expect(result).to.deep.equal({ success: true });
	});
});
