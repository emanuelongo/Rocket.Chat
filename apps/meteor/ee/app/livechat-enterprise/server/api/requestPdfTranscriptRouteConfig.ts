export const REQUEST_PDF_TRANSCRIPT_ROUTE = 'omnichannel/:rid/request-transcript';

export const requestPdfTranscriptRouteConfig = {
	authRequired: true,
	permissionsRequired: ['request-pdf-transcript'],
	license: ['livechat-enterprise'],
};
