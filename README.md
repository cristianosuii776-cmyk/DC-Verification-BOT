# VerifyBot - Discord Verification Bot with Animated Dashboard

A modern, feature-rich Discord verification bot with an animated web dashboard. Users login with their Discord account, complete reCAPTCHA verification, and automatically receive a verified role in your Discord server.

## Features

✨ **Modern Design** - Beautiful, animated dashboard inspired by RestoreCord and VaultCord  
🔐 **Secure** - reCAPTCHA v3 integration to prevent bots  
🚀 **Fast** - Lightning-fast verification process  
📱 **Responsive** - Works on desktop, tablet, and mobile  
🎭 **Animations** - Smooth animations using anime.js  
🔑 **OAuth2** - Secure Discord OAuth authentication  
💾 **Database** - SQLite database for user tracking  
⚙️ **Customizable** - Easy to configure and deploy  

## Prerequisites

- Python 3.8+
- Discord Server (with admin access)
- Discord Application (from Discord Developer Portal)
- Google reCAPTCHA keys (from Google reCAPTCHA Admin Console)
- pip (Python package manager)

## Installation

### 1. Clone or Download the Project

```bash
cd verificationbot
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your values:

```env
DISCORD_TOKEN=your_bot_token
DISCORD_CLIENT_ID=your_client_id
DISCORD_CLIENT_SECRET=your_client_secret
RECAPTCHA_SITE_KEY=your_recaptcha_site_key
RECAPTCHA_SECRET_KEY=your_recaptcha_secret_key
GUILD_ID=your_server_id
```

## Setup Guide

### Discord Application Setup

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and name it
3. Go to "Bot" section and click "Add Bot"
4. Copy the **TOKEN** - paste in `.env` as `DISCORD_TOKEN`
5. Under OAuth2 > General:
   - Copy **CLIENT ID** - paste as `DISCORD_CLIENT_ID`
   - Copy **CLIENT SECRET** - paste as `DISCORD_CLIENT_SECRET`
6. Go to OAuth2 > URL Generator:
   - Select scopes: `bot`, `identify`, `email`, `guilds`
   - Select permissions: `Manage Roles`, `Read Messages/View Channels`
   - Copy generated URL and visit it to add bot to your server
7. Get your Discord Server ID:
   - Enable Developer Mode in Discord settings
   - Right-click your server and copy ID - paste as `GUILD_ID`

### reCAPTCHA Setup

1. Go to [Google reCAPTCHA Admin Console](https://www.google.com/recaptcha/admin)
2. Click "+" to create new site
3. Enter your site name
4. Choose **reCAPTCHA v3**
5. Add domains (localhost, your domain, etc.)
6. Accept terms and submit
7. Copy **Site Key** - paste as `RECAPTCHA_SITE_KEY`
8. Copy **Secret Key** - paste as `RECAPTCHA_SECRET_KEY`

### Running the Application

**Terminal 1 - Run Discord Bot:**
```bash
python bot.py
```

**Terminal 2 - Run Flask Web Dashboard:**
```bash
cd dashboard
python app.py
```

The dashboard will be available at `http://localhost:5000`

## Project Structure

```
verificationbot/
├── bot.py                          # Discord bot (slash commands, role assignment)
├── config.py                       # Configuration file
├── database.py                     # Database models and operations
├── oauth.py                        # Discord OAuth handler
├── captcha.py                      # reCAPTCHA verification
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── .env                           # Environment variables (create from .env.example)
├── verification.db                # SQLite database (auto-created)
└── dashboard/
    ├── app.py                     # Flask web application
    ├── templates/
    │   ├── base.html             # Base template
    │   ├── index.html            # Home page
    │   ├── verify.html           # Verification page
    │   ├── dashboard.html        # User dashboard
    │   ├── 404.html              # 404 error page
    │   └── 500.html              # 500 error page
    └── static/
        ├── css/
        │   └── style.css         # Main styles with animations
        └── js/
            ├── main.js           # Main JavaScript
            ├── animations.js     # Homepage animations
            ├── verify.js         # Verification page logic
            └── dashboard.js      # Dashboard page logic
```

## How It Works

### User Flow

1. **Login**: User clicks "Login with Discord" on homepage
2. **OAuth**: Discord OAuth2 redirect - user authorizes the app
3. **Verification Session**: User redirected to verification page
4. **Captcha**: User completes reCAPTCHA v3 verification
5. **Role Assignment**: Bot automatically assigns "Verified" role
6. **Dashboard**: User sees confirmation and account details

### Backend Flow

1. **OAuth Callback** (`/callback`):
   - Verify OAuth state token
   - Exchange code for access token
   - Fetch user info from Discord API
   - Create/update user in database
   - Create verification session

2. **Verification** (`/api/verify`):
   - Verify reCAPTCHA token with Google
   - Check score (must be > 0.5 for v3)
   - Mark user as verified in database
   - Assign verified role via Discord API
   - Redirect to dashboard

3. **Role Assignment** (bot.py):
   - Listen for verification events
   - Fetch guild and member
   - Add verified role to member
   - Confirm assignment

## Discord Bot Commands

### Slash Commands

**`/verify`** - Get your verification link
- Shows a unique verification link for the user
- Link expires after 10 minutes of inactivity

**`/verification_status`** - Check your verification status
- Shows current verification state
- Displays verification time if verified

### Admin Functions

The bot automatically:
- Creates "Verified" role if it doesn't exist
- Assigns role to verified users
- Stores verification records in database

## Configuration

### Change Verification Timeout
Edit `config.py`:
```python
VERIFICATION_TIMEOUT = 600  # 10 minutes
SESSION_TIMEOUT = 3600      # 1 hour
```

### Change Captcha Score Threshold
Edit `dashboard/app.py`:
```python
CaptchaHandler.is_valid_response(captcha_result, score_threshold=0.5)
```

Lower = stricter, Higher = more lenient

### Custom Role Name
Edit `.env`:
```env
VERIFIED_ROLE_NAME=Verified  # Change to custom name
```

## Security Features

✅ **State Token Validation** - CSRF protection in OAuth  
✅ **Secure Session Management** - Session timeout enforcement  
✅ **reCAPTCHA v3** - Advanced bot detection  
✅ **HTTPS Ready** - Configure for production SSL  
✅ **Rate Limiting Ready** - Flask can be extended with rate limiting  
✅ **Input Validation** - All inputs validated  

## Troubleshooting

### Bot not assigning roles
- Check bot has "Manage Roles" permission
- Verify role exists and bot role is above it in hierarchy
- Check `GUILD_ID` in `.env` is correct

### reCAPTCHA failing
- Verify site key/secret are correct
- Check domains are added in reCAPTCHA admin
- Ensure reCAPTCHA v3 is selected

### OAuth not working
- Confirm redirect URI matches: `http://localhost:5000/callback`
- Check CLIENT_ID and CLIENT_SECRET
- Verify bot is added to server

### Database issues
- Delete `verification.db` to reset
- Database recreates automatically on first run

## Customization

### Change Colors
Edit `dashboard/static/css/style.css`:
```css
:root {
    --primary-color: #7289da;      /* Main blue */
    --accent-color: #43b581;       /* Green */
    --danger-color: #f04747;       /* Red */
}
```

### Modify Animations
Edit `dashboard/static/js/animations.js`:
```javascript
anime({
    targets: '.hero-title',
    opacity: [0, 1],
    duration: 800,  // Change animation duration
    easing: 'easeOutExpo'  // Change easing
});
```

### Add Custom Pages
1. Create HTML file in `templates/`
2. Create route in `dashboard/app.py`
3. Add styling to `static/css/style.css`

## Deployment

### Using Heroku

1. Create `Procfile`:
```
web: cd dashboard && python app.py
worker: python bot.py
```

2. Create `runtime.txt`:
```
python-3.11.0
```

3. Push to Heroku:
```bash
heroku create your-app-name
git push heroku main
```

### Using Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "dashboard/app.py"]
```

## API Endpoints

### Public Endpoints
- `GET /` - Home page
- `GET /login` - Discord login redirect
- `GET /callback` - OAuth callback (redirect here)
- `GET /api/health` - Health check

### Authenticated Endpoints
- `GET /verify` - Verification page
- `POST /api/verify` - Complete verification
- `GET /dashboard` - User dashboard
- `GET /api/user` - Get user info
- `POST /api/logout` - Logout

## Contributing

Feel free to:
- Report bugs and issues
- Suggest features
- Submit pull requests
- Fork and customize

## License

This project is open source. Feel free to use and modify!

## Support

For issues or questions:
1. Check troubleshooting section
2. Review Discord API documentation
3. Check reCAPTCHA documentation
4. Review bot.py and app.py code comments

## Credits

Built with:
- [discord.py](https://github.com/Rapptz/discord.py) - Discord API wrapper
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [anime.js](https://animejs.com/) - Animation library
- [Google reCAPTCHA](https://www.google.com/recaptcha/) - Bot detection

---

**Ready to verify?** Set up your `.env` file and run the bot and dashboard! 🚀
