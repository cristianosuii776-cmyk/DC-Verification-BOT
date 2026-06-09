# Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Get Discord Credentials
1. Go to https://discord.com/developers/applications
2. Click "New Application"
3. Go to "Bot" → "Add Bot"
4. Copy TOKEN (for DISCORD_TOKEN in .env)
5. Go to OAuth2 → Copy CLIENT ID (DISCORD_CLIENT_ID)
6. Copy CLIENT SECRET (DISCORD_CLIENT_SECRET)
7. In OAuth2 > URL Generator: Select bot + identify + email + guilds
8. Copy the URL and visit it to add bot to your server

### Step 2: Get reCAPTCHA Keys
1. Go to https://www.google.com/recaptcha/admin
2. Click "+" and create new site
3. Name: "VerifyBot"
4. Type: **reCAPTCHA v3**
5. Add domains (localhost, yourdomain.com, etc.)
6. Copy Site Key (RECAPTCHA_SITE_KEY)
7. Copy Secret Key (RECAPTCHA_SECRET_KEY)

### Step 3: Get Your Server ID
1. Enable Developer Mode in Discord (Settings > Advanced > Developer Mode)
2. Right-click your server name
3. Click "Copy Server ID" (GUILD_ID)

### Step 4: Setup Project
```bash
# Windows
setup.bat

# macOS/Linux
chmod +x setup.sh
./setup.sh
```

### Step 5: Configure .env
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```env
DISCORD_TOKEN=your_bot_token
DISCORD_CLIENT_ID=your_client_id
DISCORD_CLIENT_SECRET=your_client_secret
RECAPTCHA_SITE_KEY=your_recaptcha_site_key
RECAPTCHA_SECRET_KEY=your_recaptcha_secret_key
GUILD_ID=your_server_id
```

### Step 6: Run It!

**Terminal 1 - Bot:**
```bash
python bot.py
```

**Terminal 2 - Dashboard:**
```bash
cd dashboard
python app.py
```

Visit: **http://localhost:5000**

## 🎯 What You Get

✅ Working Discord bot with `/verify` command  
✅ Beautiful web dashboard with animations  
✅ reCAPTCHA protection  
✅ Automatic role assignment  
✅ User database  
✅ OAuth2 authentication  

## 📝 Files Created

```
verificationbot/
├── bot.py                    # Discord bot
├── config.py                 # Configuration
├── database.py              # Database models
├── oauth.py                 # OAuth handler
├── captcha.py               # reCAPTCHA handler
├── dashboard/
│   ├── app.py              # Flask app
│   ├── templates/          # HTML templates
│   └── static/             # CSS & JS
├── requirements.txt        # Dependencies
├── .env.example             # Config template
├── README.md               # Full documentation
└── QUICKSTART.md           # This file
```

## 🆘 Troubleshooting

**Bot not showing in Discord?**
- Check bot permissions in server settings
- Verify SERVER_ID in .env is correct

**OAuth not working?**
- Confirm redirect URI: http://localhost:5000/callback
- Check CLIENT_ID and SECRET in .env

**reCAPTCHA failing?**
- Verify keys in .env
- Check domains in reCAPTCHA admin

**Database error?**
- Delete `verification.db` 
- It recreates automatically

## 📚 Next Steps

1. Read [README.md](README.md) for full documentation
2. Customize colors in `dashboard/static/css/style.css`
3. Add more Discord commands in `bot.py`
4. Deploy to Heroku, Railway, or your server

## 🎨 Customize

### Change Colors
Edit `dashboard/static/css/style.css` (line 8-15):
```css
--primary-color: #7289da;    /* Blue */
--accent-color: #43b581;     /* Green */
```

### Change Role Name
Edit `.env`:
```env
VERIFIED_ROLE_NAME=Verified  # Change to whatever you want
```

## ✨ Features Included

- 🔐 reCAPTCHA v3 bot detection
- 🚀 Instant role assignment
- 📊 User tracking database
- 🎭 Smooth animations (anime.js)
- 📱 Mobile responsive design
- 🔑 Secure OAuth2 flow
- ✅ Session management
- 🎯 Clean, modern UI

## 💡 Tips

- Bot needs "Manage Roles" permission
- Bot role must be above "Verified" role
- Test with a test server first
- Check Discord/reCAPTCHA API status if issues

## 📞 Need Help?

1. Check README.md for detailed docs
2. Review code comments in bot.py and app.py
3. Check Discord.py documentation
4. Check Flask documentation

---

**You're all set! Happy verifying! 🎉**
