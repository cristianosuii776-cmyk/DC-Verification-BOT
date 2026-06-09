import { randomUUID } from 'crypto';

export default function handler(req, res) {
  const state = randomUUID();
  const params = new URLSearchParams();
  params.append('client_id', process.env.DISCORD_CLIENT_ID);
  params.append('redirect_uri', process.env.REDIRECT_URI);
  params.append('response_type', 'code');
  params.append('scope', 'identify email');
  params.append('state', state);
  params.append('prompt', 'consent');

  res.setHeader('Set-Cookie', `oauth_state=${state}; HttpOnly; Secure; SameSite=Lax; Path=/`);
  res.writeHead(302, { Location: `https://discord.com/api/oauth2/authorize?${params.toString()}` });
  res.end();
}
