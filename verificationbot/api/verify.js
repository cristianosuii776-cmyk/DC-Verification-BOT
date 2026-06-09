export default async function handler(req, res) {
  try {
    if (req.method !== 'POST') return res.status(405).end();
    const { token, userId } = req.body || {};
    if (!token || !userId) return res.status(400).json({ error: 'Missing fields' });

    const params = new URLSearchParams();
    params.append('secret', process.env.RECAPTCHA_SECRET_KEY);
    params.append('response', token);

    const r = await fetch('https://www.google.com/recaptcha/api/siteverify', {
      method: 'POST',
      body: params,
    });
    const data = await r.json();
    const threshold = parseFloat(process.env.RECAPTCHA_SCORE_THRESHOLD || '0.5');
    if (!data.success || (data.score || 0) < threshold) {
      return res.status(403).json({ success: false, detail: data });
    }

    // Notify persistent bot to assign role (via webhook)
    if (process.env.BOT_WEBHOOK_URL) {
      try {
        await fetch(process.env.BOT_WEBHOOK_URL, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ discord_id: userId }),
        });
      } catch (e) {
        console.error('BOT_WEBHOOK_URL notify failed', e);
      }
    }

    res.json({ success: true });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: 'Server error' });
  }
}
