import type { IOmnichannelRoom } from '@rocket.chat/core-typings';

type TranscriptRoom = Pick<IOmnichannelRoom, '_id' | 'open' | 'v' | 't' | 'pdfTranscriptFileId'>;

export const PDF_TRANSCRIPT_ROOM_PROJECTION = {
	_id: 1,
	open: 1,
	v: 1,
	t: 1,
	pdfTranscriptFileId: 1,
} as const;

type RequestPdfTranscriptApiHandlerDependencies = {
	findRoomById: (rid: string, options: { projection: typeof PDF_TRANSCRIPT_ROOM_PROJECTION }) => Promise<TranscriptRoom | null>;
	canAccessRoom: (room: TranscriptRoom, userId: string) => Promise<boolean>;
	requestPdfTranscript: (room: TranscriptRoom, userId: string) => Promise<void>;
};

type RequestPdfTranscriptApiHandlerParams = {
	rid: string;
	userId: string;
};

export const createRequestPdfTranscriptApiHandler = ({
	findRoomById,
	canAccessRoom,
	requestPdfTranscript,
}: RequestPdfTranscriptApiHandlerDependencies) => {
	return async ({ rid, userId }: RequestPdfTranscriptApiHandlerParams): Promise<void> => {
		const room = await findRoomById(rid, { projection: PDF_TRANSCRIPT_ROOM_PROJECTION });
		if (!room) {
			throw new Error('error-invalid-room');
		}

		if (!(await canAccessRoom(room, userId))) {
			throw new Error('error-not-allowed');
		}

		await requestPdfTranscript(room, userId);
	};
};
