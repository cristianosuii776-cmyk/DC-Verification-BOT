Vercel Deployment Guide
=======================

This guide explains how to deploy the verification dashboard to Vercel using static assets plus Serverless Functions for the OAuth callback and reCAPTCHA verification. The Discord bot itself must run on a persistent host (Railway, Render, Heroku, etc.).

1) What this adds
- `api/callback.js` - Serverless endpoint to handle Discord OAuth callback and optionally notify a bot webhook.
- `api/verify.js` - Serverless endpoint to verify reCAPTCHA tokens and notify the bot webhook to assign roles.

2) Environment variables to set in Vercel (Project → Settings → Environment Variables)
- `DISCORD_CLIENT_ID`  (required for OAuth)
- `DISCORD_CLIENT_SECRET`  (required for OAuth)
- `RECAPTCHA_SECRET_KEY`  (server-side reCAPTCHA verification)
- `RECAPTCHA_SITE_KEY`  (client-side; used in frontend JS)
- `REDIRECT_URI`  (set to https://<your-vercel-domain>/api/callback)
- `FRONTEND_URL`  (e.g. https://<your-vercel-domain>)
- `BOT_WEBHOOK_URL`  (optional; the persistent bot's public endpoint to receive verification webhooks)
- `RECAPTCHA_SCORE_THRESHOLD`  (optional; default 0.5)

3) Update Google reCAPTCHA
- Add your Vercel domain (e.g. `your-app.vercel.app`) to allowed domains in the reCAPTCHA admin console.

4) Update Discord OAuth Redirect
- In the Discord Developer Portal, set the OAuth2 redirect URI to: `https://<your-vercel-domain>/api/callback`.

5) Frontend notes
- The static verify page uses `window.RECAPTCHA_SITE_KEY` in `dashboard/verify.html`; replace `YOUR_RECAPTCHA_SITE_KEY` with your actual site key.
- Use the `RECAPTCHA_SITE_KEY` in the client (verify page) to obtain tokens and POST them to `/api/verify` with JSON `{ token, userId }`.
- Login starts at `/api/login`, which redirects the user to Discord OAuth and returns them to `/api/callback`.
- Example client POST (fetch):

```javascript
await fetch('/api/verify', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ token: tokenFromRecaptcha, userId: discordUserId }),
});
```

6) Database and state
- Vercel is ephemeral; do NOT rely on SQLite for shared state across functions.
- Options:
  - Use a managed Postgres (Supabase, Railway Postgres).
  - Let the persistent bot handle assigning roles and storing verification state in its own DB.
  - Use a lightweight external store (Redis, Supabase) if needed.

7) Deploy
- Push the repository to GitHub and import the project in Vercel.
- Ensure `api/` exists at the repo root (Vercel will detect Serverless Functions automatically).
- Configure environment variables in Vercel.
- Set the frontend (output) folder to `vercel_static` in project settings if you serve static files.

8) Bot hosting
- Deploy `bot.py` on a persistent host (Railway, Render, Heroku, VPS). Configure the bot host with `DISCORD_TOKEN`, `GUILD_ID`, and any webhook/API credentials.
- If using `BOT_WEBHOOK_URL`, ensure it is reachable by Vercel (HTTPS) and accepts POSTs with JSON `{ discord_id }`.

9) Testing
- Deploy and visit `https://<your-vercel-domain>`.
- Start an OAuth login and confirm Discord redirects to `/api/callback`.
- Complete reCAPTCHA on the verify page and confirm `/api/verify` returns success and bot receives the webhook.

10) Security
- Keep secrets in Vercel env vars (never commit `.env`).
- Validate incoming webhooks on the bot side (use a shared secret or HMAC if possible).

If you want, I can now:
- Scaffold client-side changes to call these endpoints (convert `dashboard/templates/verify.html` JS to use `/api/verify`), or
- Add a simple `vercel.json` with build settings, or
- Help deploy the `bot.py` to Railway/Render and wire `BOT_WEBHOOK_URL`.
