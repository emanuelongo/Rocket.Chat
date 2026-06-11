import { LivechatRooms } from '@rocket.chat/models';

import { API } from '../../../../../app/api/server';
import { canAccessRoomAsync } from '../../../../../app/authorization/server/functions/canAccessRoom';
import { createRequestPdfTranscriptApiHandler } from '../lib/createRequestPdfTranscriptApiHandler';
import { requestPdfTranscript } from '../lib/requestPdfTranscript';
import { REQUEST_PDF_TRANSCRIPT_ROUTE, requestPdfTranscriptRouteConfig } from './requestPdfTranscriptRouteConfig';

const requestPdfTranscriptApiHandler = createRequestPdfTranscriptApiHandler({
	findRoomById: (rid, options) => LivechatRooms.findOneById(rid, options),
	canAccessRoom: (room, userId) => canAccessRoomAsync(room, { _id: userId }),
	requestPdfTranscript,
});

API.v1.addRoute(REQUEST_PDF_TRANSCRIPT_ROUTE, requestPdfTranscriptRouteConfig, {
	async post() {
		// Flow is as follows:
		// 1. On Test Mode, call Transcript.workOnPdf directly
		// 2. On Normal Mode, call QueueWorker.queueWork to queue the work
		// 3. OmnichannelTranscript.workOnPdf will be called by the worker to generate the transcript
		// 4. We be happy :)
		await requestPdfTranscriptApiHandler({ rid: this.urlParams.rid, userId: this.userId });

		return API.v1.success();
	},
});
