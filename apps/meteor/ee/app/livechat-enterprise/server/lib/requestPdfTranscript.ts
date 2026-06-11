import { OmnichannelTranscript, QueueWorker } from '@rocket.chat/core-services';
import type { AtLeast, IOmnichannelRoom } from '@rocket.chat/core-typings';
import ExpiryMap from 'expiry-map';

import { logger } from './logger';

// Allow to request a transcript again after 15 seconds, assuming the first one didn't complete
// This won't prevent multiple transcript generated for the same room in a multi-instance deployment since state is not shared, but we're ok with the drawbacks
export const PDF_TRANSCRIPT_REQUEST_LOCK_TTL = 15_000;

const serviceName = 'omnichannel-transcript' as const;

type TranscriptRequestLock = Pick<Map<string, boolean>, 'has' | 'set'>;

type RequestPdfTranscriptDependencies = {
	lockMap: TranscriptRequestLock;
	omnichannelTranscript: Pick<typeof OmnichannelTranscript, 'workOnPdf'>;
	queueWorker: Pick<typeof QueueWorker, 'queueWork'>;
	logger: Pick<typeof logger, 'info'>;
	isTestMode: () => boolean;
};

export const createPdfTranscriptRequestLock = (ttl = PDF_TRANSCRIPT_REQUEST_LOCK_TTL): TranscriptRequestLock =>
	new ExpiryMap<string, boolean>(ttl);

export const createRequestPdfTranscript = ({
	lockMap,
	omnichannelTranscript,
	queueWorker,
	logger,
	isTestMode,
}: RequestPdfTranscriptDependencies) => {
	return async (room: AtLeast<IOmnichannelRoom, '_id' | 'open' | 'v' | 'pdfTranscriptFileId'>, requestedBy: string): Promise<void> => {
		if (room.open) {
			throw new Error('room-still-open');
		}

		if (!room.v) {
			throw new Error('improper-room-state');
		}

		if (lockMap.has(room._id) || room.pdfTranscriptFileId) {
			logger.info({ msg: `Transcript already requested`, roomId: room._id });
			return;
		}

		lockMap.set(room._id, true);

		const details = { details: { rid: room._id, userId: requestedBy, from: serviceName } };
		// Make the whole process sync when running on test mode
		// This will prevent the usage of timeouts on the tests of this functionality :)
		if (isTestMode()) {
			await omnichannelTranscript.workOnPdf(details);
			return;
		}

		logger.info({ msg: 'Queuing work for room', roomId: room._id });
		await queueWorker.queueWork('work', `${serviceName}.workOnPdf`, details);
	};
};

export const requestPdfTranscript = createRequestPdfTranscript({
	lockMap: createPdfTranscriptRequestLock(),
	omnichannelTranscript: OmnichannelTranscript,
	queueWorker: QueueWorker,
	logger,
	isTestMode: () => Boolean(process.env.TEST_MODE),
});
