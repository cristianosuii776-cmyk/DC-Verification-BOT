function parseCookies(cookieHeader) {
  return (cookieHeader || '')
    .split(';')
    .filter(Boolean)
    .reduce((cookies, pair) => {
      const [name, ...rest] = pair.trim().split('=');
      cookies[name] = decodeURIComponent(rest.join('='));
      return cookies;
    }, {});
}

export default async function handler(req, res) {
  try {
    const { code, state } = req.query || {};
    if (!code || !state) return res.status(400).send('Missing code or state');

    const cookies = parseCookies(req.headers.cookie || '');
    if (!cookies.oauth_state || cookies.oauth_state !== state) {
      return res.status(400).send('Invalid OAuth state');
    }

    const params = new URLSearchParams();
    params.append('client_id', process.env.DISCORD_CLIENT_ID);
    params.append('client_secret', process.env.DISCORD_CLIENT_SECRET);
    params.append('grant_type', 'authorization_code');
    params.append('code', code);
    params.append('redirect_uri', process.env.REDIRECT_URI);

    const tokenResp = await fetch('https://discord.com/api/oauth2/token', {
      method: 'POST',
      body: params,
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    const tokenData = await tokenResp.json();
    if (tokenData.error) return res.status(400).json(tokenData);

    const userResp = await fetch('https://discord.com/api/users/@me', {
      headers: { Authorization: `${tokenData.token_type} ${tokenData.access_token}` },
    });
    const user = await userResp.json();

    // Optionally notify a persistent bot process via webhook
    if (process.env.BOT_WEBHOOK_URL) {
      try {
        await fetch(process.env.BOT_WEBHOOK_URL, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ discord_id: user.id, oauth: tokenData }),
        });
      } catch (e) {
        console.error('BOT_WEBHOOK_URL notify failed', e);
      }
    }

    const frontend = process.env.FRONTEND_URL || '/';
    const redirectTo = `${frontend.replace(/\/$/, '')}/verify?user=${encodeURIComponent(user.id)}`;
    res.writeHead(302, { Location: redirectTo });
    res.end();
  } catch (err) {
    console.error(err);
    res.status(500).send('Server error');
  }
}
