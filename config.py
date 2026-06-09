import os
from dotenv import load_dotenv

load_dotenv()

# Discord Bot Configuration
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
DISCORD_CLIENT_ID = os.getenv('DISCORD_CLIENT_ID')
DISCORD_CLIENT_SECRET = os.getenv('DISCORD_CLIENT_SECRET')

# Web Server Configuration
SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
FLASK_DEBUG = os.getenv('FLASK_DEBUG', False)
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')

# reCAPTCHA Configuration
RECAPTCHA_SITE_KEY = os.getenv('RECAPTCHA_SITE_KEY')
RECAPTCHA_SECRET_KEY = os.getenv('RECAPTCHA_SECRET_KEY')

# Database Configuration
DATABASE_PATH = os.getenv('DATABASE_PATH', 'verification.db')

# OAuth Configuration
DISCORD_OAUTH_URL = 'https://discord.com/api/oauth2/authorize'
DISCORD_TOKEN_URL = 'https://discord.com/api/oauth2/token'
DISCORD_API_URL = 'https://discord.com/api/v10'
REDIRECT_URI = os.getenv('REDIRECT_URI', 'http://localhost:5000/callback')

# Verified Role Configuration
VERIFIED_ROLE_NAME = os.getenv('VERIFIED_ROLE_NAME', 'Verified')
GUILD_ID = int(os.getenv('GUILD_ID', 0))  # Your Discord server ID

# Session Configuration
SESSION_TIMEOUT = 3600  # 1 hour in seconds
VERIFICATION_TIMEOUT = 600  # 10 minutes to complete verification
