import { expect } from 'chai';
import { afterEach, beforeEach, describe, it } from 'mocha';
import proxyquire from 'proxyquire';
import sinon from 'sinon';

const coreServices = {
	OmnichannelTranscript: {
		workOnPdf: sinon.stub(),
	},
	QueueWorker: {
		queueWork: sinon.stub(),
	},
};

const { createPdfTranscriptRequestLock, createRequestPdfTranscript, PDF_TRANSCRIPT_REQUEST_LOCK_TTL, requestPdfTranscript } = proxyquire
	.noCallThru()
	.load('../../../../../ee/app/livechat-enterprise/server/lib/requestPdfTranscript.ts', {
		'@rocket.chat/core-services': coreServices,
	});

describe('requestPdfTranscript', () => {
	const logger = {
		info: sinon.stub(),
	};
	let workOnPdfStub: sinon.SinonStub;
	let queueWorkStub: sinon.SinonStub;
	let testMode: boolean;
	let requestTranscript: typeof requestPdfTranscript;

	beforeEach(() => {
		workOnPdfStub = coreServices.OmnichannelTranscript.workOnPdf;
		queueWorkStub = coreServices.QueueWorker.queueWork;
		workOnPdfStub.resetHistory();
		queueWorkStub.resetHistory();
		logger.info.resetHistory();
		testMode = false;
		requestTranscript = createRequestPdfTranscript({
			lockMap: createPdfTranscriptRequestLock(),
			omnichannelTranscript: coreServices.OmnichannelTranscript,
			queueWorker: coreServices.QueueWorker,
			logger,
			isTestMode: () => testMode,
		});
	});

	afterEach(() => {
		sinon.restore();
	});

	it('should throw an error if room is still open', async () => {
		// Arrange
		const room = { open: true };

		// Act and assert
		await expect(requestTranscript(room, 'userId')).to.be.rejectedWith('room-still-open');
		expect(workOnPdfStub.notCalled).to.be.true;
		expect(queueWorkStub.notCalled).to.be.true;
	});

	it('should throw an error if room doesnt have a v property', async () => {
		// Arrange
		const room = {};

		// Act and assert
		await expect(requestTranscript(room, 'userId')).to.be.rejectedWith('improper-room-state');
		expect(workOnPdfStub.notCalled).to.be.true;
		expect(queueWorkStub.notCalled).to.be.true;
	});

	it('should not allow to request a transcript if it already exists', async () => {
		// Arrange
		const room = { _id: 'roomId', v: 1, pdfTranscriptFileId: 'pdfFileId' };

		// Act
		const result = await requestTranscript(room, 'userId');

		// Assert
		expect(result).to.be.undefined;
		expect(logger.info.calledOnceWithExactly({ msg: 'Transcript already requested', roomId: room._id })).to.be.true;
		expect(workOnPdfStub.notCalled).to.be.true;
		expect(queueWorkStub.notCalled).to.be.true;
	});

	it('should not allow to request a transcript if it was already requested during the previous 15 seconds', async () => {
		// Arrange
		const room = { _id: 'roomId', v: 1 };

		// Act
		await requestTranscript(room, 'userId');
		const result = await requestTranscript(room, 'userId');

		// Assert
		expect(result).to.be.undefined;
		expect(workOnPdfStub.notCalled).to.be.true;
		expect(queueWorkStub.calledOnce).to.be.true;
		expect(logger.info.calledWithExactly({ msg: 'Transcript already requested', roomId: room._id })).to.be.true;
	});

	it('should allow requesting the transcript again when the 15-second lock expires', async () => {
		// Arrange
		const clock = sinon.useFakeTimers();
		const room = { _id: 'roomId', v: 1 };
		requestTranscript = createRequestPdfTranscript({
			lockMap: createPdfTranscriptRequestLock(),
			omnichannelTranscript: coreServices.OmnichannelTranscript,
			queueWorker: coreServices.QueueWorker,
			logger,
			isTestMode: () => false,
		});

		// Act and assert: first request creates the lock
		await requestTranscript(room, 'userId');
		expect(queueWorkStub.calledOnce).to.be.true;

		// Act and assert: one millisecond before expiry is still locked
		await clock.tickAsync(PDF_TRANSCRIPT_REQUEST_LOCK_TTL - 1);
		await requestTranscript(room, 'userId');
		expect(queueWorkStub.calledOnce).to.be.true;

		// Act and assert: at the expiry boundary a new request is accepted
		await clock.tickAsync(1);
		await requestTranscript(room, 'userId');
		expect(queueWorkStub.calledTwice).to.be.true;
	});

	it('should call workOnPdf if TEST_MODE is true', async () => {
		// Arrange
		testMode = true;
		const room = { _id: 'roomId', v: {} };

		// Act
		await requestTranscript(room, 'userId');

		// Assert
		expect(
			workOnPdfStub.calledOnceWithExactly({
				details: { rid: room._id, userId: 'userId', from: 'omnichannel-transcript' },
			}),
		).to.be.true;
		expect(queueWorkStub.notCalled).to.be.true;
	});

	it('should queue work if TEST_MODE is not set', async () => {
		// Arrange
		const room = { _id: 'roomId', v: {} };

		// Act
		await requestTranscript(room, 'userId');

		// Assert
		expect(workOnPdfStub.notCalled).to.be.true;
		expect(
			queueWorkStub.calledOnceWithExactly('work', 'omnichannel-transcript.workOnPdf', {
				details: { rid: room._id, userId: 'userId', from: 'omnichannel-transcript' },
			}),
		).to.be.true;
	});

	it('should preserve the production wiring', async () => {
		// Arrange
		const previousTestMode = process.env.TEST_MODE;
		process.env.TEST_MODE = 'true';
		const room = { _id: 'production-room', v: {} };

		try {
			// Act
			await requestPdfTranscript(room, 'userId');

			// Assert
			expect(
				workOnPdfStub.calledOnceWithExactly({
					details: { rid: room._id, userId: 'userId', from: 'omnichannel-transcript' },
				}),
			).to.be.true;
		} finally {
			if (previousTestMode === undefined) {
				delete process.env.TEST_MODE;
			} else {
				process.env.TEST_MODE = previousTestMode;
			}
		}
	});
});
