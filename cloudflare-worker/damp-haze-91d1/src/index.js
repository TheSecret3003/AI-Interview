// Relay for Gemini TTS: the VPS region is blocked by Google, so the backend
// calls this worker (GEMINI_TTS_BASE_URL) and the worker forwards to Google.
// Secrets (set via `wrangler secret put`): RELAY_SECRET, GEMINI_API_KEY.
export default {
	async fetch(request, env) {
		if (request.method !== 'POST') return new Response('Method Not Allowed', { status: 405 });
		if (!env.RELAY_SECRET || request.headers.get('x-relay-auth') !== env.RELAY_SECRET) {
			return new Response('Unauthorized', { status: 401 });
		}

		const url = new URL(request.url);
		if (!url.pathname.startsWith('/v1beta/models/')) return new Response('Not Found', { status: 404 });

		return fetch('https://generativelanguage.googleapis.com' + url.pathname, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json', 'x-goog-api-key': env.GEMINI_API_KEY },
			body: request.body,
		});
	},
};
