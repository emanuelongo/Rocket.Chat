import { expect } from 'chai';
import { beforeEach, describe, it } from 'mocha';
import sinon from 'sinon';

import {
	REQUEST_PDF_TRANSCRIPT_ROUTE,
	requestPdfTranscriptRouteConfig,
} from '../../../../../ee/app/livechat-enterprise/server/api/requestPdfTranscriptRouteConfig';
import {
	createRequestPdfTranscriptApiHandler,
	PDF_TRANSCRIPT_ROOM_PROJECTION,
} from '../../../../../ee/app/livechat-enterprise/server/lib/createRequestPdfTranscriptApiHandler';

describe('createRequestPdfTranscriptApiHandler', () => {
	const room = {
		_id: 'roomId',
		open: false,
		v: { _id: 'visitorId' },
		t: 'l',
	};
	const findRoomById = sinon.stub();
	const canAccessRoom = sinon.stub();
	const requestPdfTranscript = sinon.stub();
	const handler = createRequestPdfTranscriptApiHandler({
		findRoomById,
		canAccessRoom,
		requestPdfTranscript,
	});

	beforeEach(() => {
		findRoomById.reset();
		canAccessRoom.reset();
		requestPdfTranscript.reset();
	});

	it('should reject an unknown room using the minimum projection', async () => {
		// Arrange
		findRoomById.resolves(null);

		// Act and assert
		await expect(handler({ rid: room._id, userId: 'userId' })).to.be.rejectedWith('error-invalid-room');
		expect(findRoomById.calledOnceWithExactly(room._id, { projection: PDF_TRANSCRIPT_ROOM_PROJECTION })).to.be.true;
		expect(canAccessRoom.notCalled).to.be.true;
		expect(requestPdfTranscript.notCalled).to.be.true;
	});

	it('should reject a user who cannot access the room', async () => {
		// Arrange
		findRoomById.resolves(room);
		canAccessRoom.resolves(false);

		// Act and assert
		await expect(handler({ rid: room._id, userId: 'userId' })).to.be.rejectedWith('error-not-allowed');
		expect(canAccessRoom.calledOnceWithExactly(room, 'userId')).to.be.true;
		expect(requestPdfTranscript.notCalled).to.be.true;
	});

	it('should delegate a valid request to the transcript use case', async () => {
		// Arrange
		findRoomById.resolves(room);
		canAccessRoom.resolves(true);

		// Act
		const result = await handler({ rid: room._id, userId: 'userId' });

		// Assert
		expect(result).to.be.undefined;
		expect(requestPdfTranscript.calledOnceWithExactly(room, 'userId')).to.be.true;
	});

	it('should propagate errors from the transcript use case', async () => {
		// Arrange
		findRoomById.resolves(room);
		canAccessRoom.resolves(true);
		requestPdfTranscript.rejects(new Error('room-still-open'));

		// Act and assert
		await expect(handler({ rid: room._id, userId: 'userId' })).to.be.rejectedWith('room-still-open');
	});

	it('should preserve the authentication, permission and license requirements', () => {
		expect(REQUEST_PDF_TRANSCRIPT_ROUTE).to.equal('omnichannel/:rid/request-transcript');
		expect(requestPdfTranscriptRouteConfig).to.deep.equal({
			authRequired: true,
			permissionsRequired: ['request-pdf-transcript'],
			license: ['livechat-enterprise'],
		});
	});
});
