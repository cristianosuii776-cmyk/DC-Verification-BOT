import requests
import secrets
import base64
from urllib.parse import urlencode, parse_qs, urlparse
from config import (
    DISCORD_CLIENT_ID, DISCORD_CLIENT_SECRET, DISCORD_OAUTH_URL,
    DISCORD_TOKEN_URL, DISCORD_API_URL, REDIRECT_URI
)


class DiscordOAuth:
    """Handle Discord OAuth2 authentication"""
    
    SCOPES = ['identify', 'email', 'guilds']
    
    @staticmethod
    def get_authorization_url(state=None):
        """
        Generate Discord OAuth authorization URL
        
        Args:
            state: Optional state parameter for CSRF protection
            
        Returns:
            tuple: (authorization_url, state)
        """
        if state is None:
            state = secrets.token_urlsafe(32)
        
        params = {
            'client_id': DISCORD_CLIENT_ID,
            'redirect_uri': REDIRECT_URI,
            'response_type': 'code',
            'scope': ' '.join(DiscordOAuth.SCOPES),
            'state': state
        }
        
        url = f"{DISCORD_OAUTH_URL}?{urlencode(params)}"
        return url, state
    
    @staticmethod
    def exchange_code_for_token(code):
        """
        Exchange authorization code for access token
        
        Args:
            code: Authorization code from Discord
            
        Returns:
            dict: Token response or None if failed
        """
        try:
            data = {
                'client_id': DISCORD_CLIENT_ID,
                'client_secret': DISCORD_CLIENT_SECRET,
                'grant_type': 'authorization_code',
                'code': code,
                'redirect_uri': REDIRECT_URI
            }
            
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            response = requests.post(
                DISCORD_TOKEN_URL,
                data=data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error exchanging code: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Error in token exchange: {e}")
            return None
    
    @staticmethod
    def get_user_info(access_token):
        """
        Get current user information from Discord
        
        Args:
            access_token: Discord OAuth access token
            
        Returns:
            dict: User info or None if failed
        """
        try:
            headers = {
                'Authorization': f'Bearer {access_token}'
            }
            
            response = requests.get(
                f'{DISCORD_API_URL}/users/@me',
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error getting user info: {response.status_code}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Error getting user info: {e}")
            return None
    
    @staticmethod
    def get_user_guilds(access_token):
        """
        Get user's Discord guilds
        
        Args:
            access_token: Discord OAuth access token
            
        Returns:
            list: User's guilds or empty list if failed
        """
        try:
            headers = {
                'Authorization': f'Bearer {access_token}'
            }
            
            response = requests.get(
                f'{DISCORD_API_URL}/users/@me/guilds',
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return []
                
        except requests.exceptions.RequestException as e:
            print(f"Error getting user guilds: {e}")
            return []
    
    @staticmethod
    def refresh_access_token(refresh_token):
        """
        Refresh an expired access token
        
        Args:
            refresh_token: Discord refresh token
            
        Returns:
            dict: New token response or None if failed
        """
        try:
            data = {
                'client_id': DISCORD_CLIENT_ID,
                'client_secret': DISCORD_CLIENT_SECRET,
                'grant_type': 'refresh_token',
                'refresh_token': refresh_token
            }
            
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            response = requests.post(
                DISCORD_TOKEN_URL,
                data=data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Error refreshing token: {e}")
            return None
    
    @staticmethod
    def verify_state(state, stored_state):
        """
        Verify state parameter matches (CSRF protection)
        
        Args:
            state: State from callback
            stored_state: State stored in session
            
        Returns:
            bool: True if valid
        """
        return state == stored_state and state is not None
