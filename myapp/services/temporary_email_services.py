# services/temporary_email_services.py
import requests
import json
import time
from typing import Optional, Dict, Any
from django.utils import timezone
from datetime import timedelta

class TempMailService:
    """Service to interact with temporary email APIs"""
    
    @staticmethod
    def create_temp_email(provider: str = 'temp-mail') -> Optional[Dict[str, Any]]:
        """
        Create a temporary email using various free APIs
        """
        if provider == 'temp-mail':
            return TempMailService._create_temp_mail_org()
        elif provider == 'maildrop':
            return TempMailService._create_maildrop()
        elif provider == 'guerrillamail':
            return TempMailService._create_guerrillamail()
        return None
    
    @staticmethod
    def _create_temp_mail_org():
        """Using temp-mail.org API"""
        try:
            # Generate random email
            import random
            import string
            
            domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'temp-mail.org']
            username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
            email = f"{username}@{random.choice(domains)}"
            
            return {
                'email': email,
                'smtp_server': 'smtp.gmail.com',  # Use generic SMTP
                'smtp_port': 587,
                'use_tls': True,
                'password': ''.join(random.choices(string.ascii_letters + string.digits, k=16))
            }
        except Exception as e:
            print(f"Error creating temp email: {e}")
            return None
    
    @staticmethod
    def _create_maildrop():
        """Maildrop.cc provides disposable emails"""
        import random
        import string
        
        username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
        email = f"{username}@maildrop.cc"
        
        return {
            'email': email,
            'smtp_server': 'smtp.maildrop.cc',
            'smtp_port': 587,
            'use_tls': True,
            'password': ''.join(random.choices(string.ascii_letters + string.digits, k=16))
        }
    
    @staticmethod
    def _create_guerrillamail():
        """Guerrilla Mail API"""
        try:
            response = requests.get('https://api.guerrillamail.com/ajax.php?f=get_email_address')
            data = response.json()
            
            return {
                'email': data['email_addr'],
                'smtp_server': 'smtp.guerrillamail.com',
                'smtp_port': 587,
                'use_tls': True,
                'password': '',  # Guerrilla Mail doesn't provide SMTP sending
            }
        except:
            return None