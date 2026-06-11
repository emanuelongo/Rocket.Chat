import type { Credentials } from '@rocket.chat/api-client';
import type supertest from 'supertest';
import type { Response } from 'supertest';

type RocketChatRequest = ReturnType<typeof supertest>;

export class UseRocketChatApi {
	public constructor(
		private readonly request: RocketChatRequest,
		private readonly apiPath: (path: string) => string,
	) {}

	public post(path: string) {
		return this.request.post(this.apiPath(path));
	}

	public get(path: string) {
		return this.request.get(this.apiPath(path));
	}
}

export interface Interaction {
	performAs(actor: Actor): Promise<void>;
}

export interface Task {
	performAs(actor: Actor): Promise<void>;
}

export interface Question<TAnswer> {
	answeredBy(actor: Actor): Promise<TAnswer>;
}

export class Actor {
	private response?: Response;

	public constructor(
		public readonly name: string,
		public readonly api: UseRocketChatApi,
	) {}

	public async attemptsTo(...activities: Array<Task | Interaction>): Promise<void> {
		for (const activity of activities) {
			await activity.performAs(this);
		}
	}

	public asks<TAnswer>(question: Question<TAnswer>): Promise<TAnswer> {
		return question.answeredBy(this);
	}

	public rememberResponse(response: Response): void {
		this.response = response;
	}

	public recallResponse(): Response {
		if (!this.response) {
			throw new Error(`${this.name} has no recorded HTTP response`);
		}

		return this.response;
	}
}

export class PostTranscriptRequest implements Interaction {
	private constructor(
		private readonly roomId: string,
		private readonly credentials?: Credentials,
	) {}

	public static for(roomId: string, credentials?: Credentials): PostTranscriptRequest {
		return new PostTranscriptRequest(roomId, credentials);
	}

	public async performAs(actor: Actor): Promise<void> {
		const request = actor.api.post(`omnichannel/${this.roomId}/request-transcript`);
		const response = this.credentials ? await request.set(this.credentials) : await request;
		actor.rememberResponse(response);
	}
}

export class RequestPdfTranscript implements Task {
	private constructor(
		private readonly roomId: string,
		private readonly credentials?: Credentials,
	) {}

	public static for(roomId: string, credentials?: Credentials): RequestPdfTranscript {
		return new RequestPdfTranscript(roomId, credentials);
	}

	public async performAs(actor: Actor): Promise<void> {
		await PostTranscriptRequest.for(this.roomId, this.credentials).performAs(actor);
	}
}

export class ResponseStatus implements Question<number> {
	public async answeredBy(actor: Actor): Promise<number> {
		return actor.recallResponse().status;
	}
}

export class GeneratedTranscript implements Question<string> {
	private constructor(
		private readonly roomId: string,
		private readonly credentials: Credentials,
		private readonly timeoutMs: number,
	) {}

	public static for(roomId: string, credentials: Credentials, timeoutMs = 30_000): GeneratedTranscript {
		return new GeneratedTranscript(roomId, credentials, timeoutMs);
	}

	public async answeredBy(actor: Actor): Promise<string> {
		const deadline = Date.now() + this.timeoutMs;

		while (Date.now() < deadline) {
			const response = await actor.api.get('channels.info').set(this.credentials).query({ roomId: this.roomId }).expect(200);
			const fileId = response.body.channel.pdfTranscriptFileId;

			if (typeof fileId === 'string') {
				return fileId;
			}

			await new Promise((resolve) => setTimeout(resolve, 500));
		}

		throw new Error(`PDF transcript was not generated for room ${this.roomId} within ${this.timeoutMs} ms`);
	}
}
