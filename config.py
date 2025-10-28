# Configuration settings for Personal Finance Analytics Application
import os

class Config:
    # MongoDB Configuration
    MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
    DATABASE_NAME = 'personal_finance_db'
    COLLECTION_NAME = 'financial_records'
    
    # Application Settings
    APP_TITLE = "Personal Finance Analytics Dashboard"
    APP_VERSION = "1.0.0"
    
    # GUI Settings
    WINDOW_WIDTH = 1400
    WINDOW_HEIGHT = 900
    THEME_COLOR = "#2E3440"
    ACCENT_COLOR = "#5E81AC"
    
    # Data Processing
    CSV_FILE_PATH = 'personal_finance_tracker_dataset.csv'
    BATCH_SIZE = 1000
    
    # Analytics Settings
    FRAUD_THRESHOLD = 0.5
    HIGH_STRESS_THRESHOLD = 7.0
    LOW_CREDIT_SCORE_THRESHOLD = 650