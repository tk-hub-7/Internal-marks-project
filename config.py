import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # MongoDB Atlas
    MONGO_URI = os.getenv(
        'MONGO_URI', 
        'mongodb://localhost:27017/student_management'
    )
    
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Email
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True') == 'True'
    MAIL_USERNAME = os.getenv('MAIL_USERNAME')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER')
    
    # Google Form
    GOOGLE_FORM_BASE_URL = os.getenv('GOOGLE_FORM_BASE_URL', 'https://docs.google.com/forms/d/e/1FAIpQLSf3DpKZ3lLcagid9YUGxID1chPLI8Fkn-M9GVXsE3ire4i0kw/viewform?usp=header')
    
    # Webhook secret for Google Apps Script
    WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET', 'gform-webhook-secret-2024')
    
    # Admin registration password
    ADMIN_REGISTRATION_PASSWORD = os.getenv('ADMIN_REGISTRATION_PASSWORD', 'karthik93475')
    
    # Session
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour
