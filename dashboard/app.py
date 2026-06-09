from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from functools import wraps
import secrets
import logging
from datetime import datetime, timedelta
from config import (
    SECRET_KEY, FLASK_DEBUG, GUILD_ID, VERIFIED_ROLE_NAME, 
    VERIFICATION_TIMEOUT, SESSION_TIMEOUT
)
from database import Database
from oauth import DiscordOAuth
from captcha import CaptchaHandler
from bot import assign_verified_role
import asyncio

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = SECRET_KEY
CORS(app)

# Initialize database
db = Database()


@app.before_request
def load_logged_in_user():
    """Load user from session"""
    user_id = session.get('user_id')
    if user_id is None:
        session['user'] = None
    else:
        session['user'] = db.get_user(user_id)


def login_required(f):
    """Decorator for routes requiring login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('user') is None:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/login')
def login():
    """Discord login redirect"""
    auth_url, state = DiscordOAuth.get_authorization_url()
    session['oauth_state'] = state
    session.permanent = True
    app.permanent_session_lifetime = timedelta(seconds=SESSION_TIMEOUT)
    return redirect(auth_url)


@app.route('/callback')
def callback():
    """Discord OAuth callback"""
    try:
        # Verify state parameter
        code = request.args.get('code')
        state = request.args.get('state')
        error = request.args.get('error')
        
        if error:
            logger.warning(f"OAuth error: {error}")
            return redirect(url_for('index'))
        
        if not code or not state:
            return redirect(url_for('index'))
        
        stored_state = session.get('oauth_state')
        if not DiscordOAuth.verify_state(state, stored_state):
            logger.warning("State mismatch in OAuth callback")
            return redirect(url_for('index'))
        
        # Exchange code for token
        token_data = DiscordOAuth.exchange_code_for_token(code)
        if not token_data:
            logger.error("Failed to exchange code for token")
            return redirect(url_for('index'))
        
        # Get user info
        user_info = DiscordOAuth.get_user_info(token_data['access_token'])
        if not user_info:
            logger.error("Failed to get user info")
            return redirect(url_for('index'))
        
        discord_id = user_info['id']
        username = user_info.get('username', 'Unknown')
        email = user_info.get('email')
        avatar = user_info.get('avatar')
        
        # Build avatar URL
        avatar_url = f"https://cdn.discordapp.com/avatars/{discord_id}/{avatar}.png" if avatar else None
        
        # Create or update user
        existing_user = db.get_user(discord_id)
        if not existing_user:
            db.create_user(discord_id, username, email, avatar_url)
        else:
            db.update_user(discord_id, username=username, email=email, avatar_url=avatar_url)
        
        # Save OAuth token
        expires_in = token_data.get('expires_in', 604800)  # Default 7 days
        db.save_oauth_token(
            discord_id,
            token_data['access_token'],
            token_data.get('refresh_token'),
            token_data['token_type'],
            expires_in
        )
        
        # Create verification session
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(seconds=VERIFICATION_TIMEOUT)
        db.create_verification_session(session_token, discord_id, expires_at)
        
        # Set session
        session['user_id'] = discord_id
        session['session_token'] = session_token
        session['user'] = db.get_user(discord_id)
        
        return redirect(url_for('verify'))
        
    except Exception as e:
        logger.error(f"Error in OAuth callback: {e}")
        return redirect(url_for('index'))


@app.route('/verify')
@login_required
def verify():
    """Verification page"""
    user = session.get('user')
    
    # Check if already verified
    if user and user['verified']:
        return redirect(url_for('dashboard'))
    
    # Check session validity
    session_token = session.get('session_token')
    if session_token:
        verify_session = db.get_verification_session(session_token)
        if verify_session:
            expires_at = datetime.fromisoformat(verify_session['expires_at'])
            if datetime.utcnow() > expires_at:
                session.clear()
                return redirect(url_for('index'))
    
    return render_template('verify.html', recaptcha_site_key=CaptchaHandler.get_site_key())


@app.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    user = session.get('user')
    
    if not user or not user['verified']:
        return redirect(url_for('verify'))
    
    return render_template('dashboard.html', user=user)


@app.route('/api/verify', methods=['POST'])
@login_required
def api_verify():
    """API endpoint to complete verification"""
    try:
        data = request.get_json()
        recaptcha_token = data.get('recaptcha_token')
        
        if not recaptcha_token:
            return jsonify({'success': False, 'message': 'reCAPTCHA token required'}), 400
        
        # Verify reCAPTCHA
        captcha_result = CaptchaHandler.verify_captcha(recaptcha_token)
        
        if not CaptchaHandler.is_valid_response(captcha_result, score_threshold=0.5):
            return jsonify({
                'success': False,
                'message': 'reCAPTCHA verification failed',
                'errors': captcha_result.get('error-codes', [])
            }), 400
        
        # Get user
        user_id = session.get('user_id')
        user = db.get_user(user_id)
        
        if not user:
            return jsonify({'success': False, 'message': 'User not found'}), 404
        
        # Update verification session
        session_token = session.get('session_token')
        if session_token:
            db.update_verification_session(
                session_token,
                captcha_verified=True,
                status='completed'
            )
        
        # Mark user as verified
        db.mark_verified(user_id)
        
        # Assign verified role in Discord (async)
        try:
            if GUILD_ID > 0:
                loop = asyncio.new_event_loop()
                loop.run_until_complete(assign_verified_role(int(user_id), GUILD_ID))
        except Exception as e:
            logger.error(f"Error assigning role: {e}")
            # Still count as verified even if role assignment fails
        
        # Update session
        session['user'] = db.get_user(user_id)
        
        return jsonify({
            'success': True,
            'message': 'Verification completed successfully!',
            'redirect': url_for('dashboard')
        })
        
    except Exception as e:
        logger.error(f"Error in verification: {e}")
        return jsonify({'success': False, 'message': 'An error occurred'}), 500


@app.route('/api/user')
@login_required
def api_user():
    """Get current user info"""
    user = session.get('user')
    
    if not user:
        return jsonify({'error': 'Not authenticated'}), 401
    
    return jsonify({
        'discord_id': user['discord_id'],
        'username': user['username'],
        'email': user['email'],
        'avatar_url': user['avatar_url'],
        'verified': bool(user['verified']),
        'verified_at': user['verified_at'],
        'created_at': user['created_at']
    })


@app.route('/api/logout', methods=['POST'])
def api_logout():
    """Logout user"""
    session.clear()
    return jsonify({'success': True})


@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok'})


@app.errorhandler(404)
def not_found(e):
    """404 error handler"""
    return render_template('404.html'), 404


@app.errorhandler(500)
def server_error(e):
    """500 error handler"""
    logger.error(f"Server error: {e}")
    return render_template('500.html'), 500


if __name__ == '__main__':
    from config import FLASK_HOST, FLASK_PORT
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
