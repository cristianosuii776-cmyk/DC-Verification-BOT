import requests
import json
from config import RECAPTCHA_SECRET_KEY, RECAPTCHA_SITE_KEY

class CaptchaHandler:
    """Handle reCAPTCHA verification"""
    
    RECAPTCHA_VERIFY_URL = 'https://www.google.com/recaptcha/api/siteverify'
    
    @staticmethod
    def verify_captcha(token):
        """
        Verify reCAPTCHA token
        
        Args:
            token: reCAPTCHA token from frontend
            
        Returns:
            dict: {
                'success': bool,
                'score': float (for reCAPTCHA v3),
                'action': str,
                'challenge_ts': str,
                'hostname': str,
                'error_codes': list
            }
        """
        try:
            data = {
                'secret': RECAPTCHA_SECRET_KEY,
                'response': token
            }
            
            response = requests.post(CaptchaHandler.RECAPTCHA_VERIFY_URL, data=data, timeout=10)
            result = response.json()
            
            return result
            
        except requests.exceptions.RequestException as e:
            print(f"Error verifying reCAPTCHA: {e}")
            return {
                'success': False,
                'error_codes': ['connection_error']
            }
    
    @staticmethod
    def is_valid_response(captcha_response, score_threshold=0.5):
        """
        Check if captcha response is valid
        
        Args:
            captcha_response: Response from verify_captcha
            score_threshold: Minimum score for v3 (0.0 to 1.0)
            
        Returns:
            bool: True if valid
        """
        if not captcha_response.get('success'):
            return False
        
        # For reCAPTCHA v3, check score
        if 'score' in captcha_response:
            return captcha_response['score'] >= score_threshold
        
        # For reCAPTCHA v2, just check success
        return True
    
    @staticmethod
    def get_site_key():
        """Get reCAPTCHA site key for frontend"""
        return RECAPTCHA_SITE_KEY


class LocalCaptcha:
    """Fallback local captcha implementation"""
    
    @staticmethod
    def generate_simple_captcha():
        """Generate a simple math captcha"""
        import random
        
        num1 = random.randint(1, 10)
        num2 = random.randint(1, 10)
        operations = ['+', '-', '*']
        operation = random.choice(operations)
        
        if operation == '+':
            answer = num1 + num2
        elif operation == '-':
            answer = num1 - num2
        else:  # *
            answer = num1 * num2
        
        question = f"{num1} {operation} {num2}"
        
        return {
            'question': question,
            'answer': str(answer)
        }
    
    @staticmethod
    def verify_simple_captcha(user_answer, correct_answer):
        """Verify simple captcha answer"""
        return str(user_answer).strip() == str(correct_answer).strip()
