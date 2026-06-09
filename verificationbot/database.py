import sqlite3
import json
from datetime import datetime
from pathlib import Path
from config import DATABASE_PATH

class Database:
    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                discord_id TEXT UNIQUE NOT NULL,
                username TEXT NOT NULL,
                email TEXT,
                avatar_url TEXT,
                verified BOOLEAN DEFAULT 0,
                verified_at TIMESTAMP,
                captcha_passed BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Verification Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS verification_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_token TEXT UNIQUE NOT NULL,
                discord_id TEXT NOT NULL,
                captcha_verified BOOLEAN DEFAULT 0,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP,
                FOREIGN KEY (discord_id) REFERENCES users(discord_id)
            )
        ''')
        
        # OAuth Tokens table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS oauth_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                discord_id TEXT UNIQUE NOT NULL,
                access_token TEXT NOT NULL,
                refresh_token TEXT,
                token_type TEXT,
                expires_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (discord_id) REFERENCES users(discord_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_user(self, discord_id, username, email=None, avatar_url=None):
        """Create a new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (discord_id, username, email, avatar_url)
                VALUES (?, ?, ?, ?)
            ''', (discord_id, username, email, avatar_url))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # User already exists
            return None
        finally:
            conn.close()
    
    def get_user(self, discord_id):
        """Get user by Discord ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE discord_id = ?', (discord_id,))
        user = cursor.fetchone()
        conn.close()
        return user
    
    def update_user(self, discord_id, **kwargs):
        """Update user data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        allowed_fields = ['username', 'email', 'avatar_url', 'verified', 'captcha_passed']
        update_fields = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not update_fields:
            conn.close()
            return False
        
        update_fields['updated_at'] = datetime.utcnow()
        
        set_clause = ', '.join([f'{k} = ?' for k in update_fields.keys()])
        values = list(update_fields.values())
        values.append(discord_id)
        
        cursor.execute(f'UPDATE users SET {set_clause} WHERE discord_id = ?', values)
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    
    def mark_verified(self, discord_id):
        """Mark user as verified"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users 
            SET verified = 1, verified_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
            WHERE discord_id = ?
        ''', (discord_id,))
        conn.commit()
        conn.close()
    
    def create_verification_session(self, session_token, discord_id, expires_at):
        """Create a verification session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO verification_sessions (session_token, discord_id, expires_at)
            VALUES (?, ?, ?)
        ''', (session_token, discord_id, expires_at))
        conn.commit()
        conn.close()
    
    def get_verification_session(self, session_token):
        """Get verification session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM verification_sessions WHERE session_token = ?', (session_token,))
        session = cursor.fetchone()
        conn.close()
        return session
    
    def update_verification_session(self, session_token, captcha_verified=None, status=None):
        """Update verification session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        values = []
        
        if captcha_verified is not None:
            updates.append('captcha_verified = ?')
            values.append(captcha_verified)
        
        if status is not None:
            updates.append('status = ?')
            values.append(status)
        
        if not updates:
            conn.close()
            return False
        
        values.append(session_token)
        
        set_clause = ', '.join(updates)
        cursor.execute(f'UPDATE verification_sessions SET {set_clause} WHERE session_token = ?', values)
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    
    def save_oauth_token(self, discord_id, access_token, refresh_token, token_type, expires_in):
        """Save OAuth token"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        expires_at = datetime.utcnow().timestamp() + expires_in
        
        cursor.execute('''
            INSERT OR REPLACE INTO oauth_tokens (discord_id, access_token, refresh_token, token_type, expires_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (discord_id, access_token, refresh_token, token_type, expires_at))
        
        conn.commit()
        conn.close()
    
    def get_oauth_token(self, discord_id):
        """Get OAuth token"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM oauth_tokens WHERE discord_id = ?', (discord_id,))
        token = cursor.fetchone()
        conn.close()
        return token
    
    def get_all_verified_users(self):
        """Get all verified users"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE verified = 1')
        users = cursor.fetchall()
        conn.close()
        return users
