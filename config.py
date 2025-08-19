"""
Configuration settings for the Vehicle Registration Dashboard
"""

import os
from datetime import datetime, timedelta

# Base configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
DATABASE_PATH = os.path.join(DATA_DIR, 'database.db')

# Vahan Dashboard URLs and endpoints
VAHAN_BASE_URL = "https://vahan.parivahan.gov.in/vahan4dashboard"
VAHAN_API_ENDPOINTS = {
    'vehicle_data': '/vahan/view/reportview.xhtml',
    'manufacturer_data': '/vahan/view/reportview.xhtml'
}

# Data collection settings
DEFAULT_START_DATE = datetime(2020, 1, 1)
DEFAULT_END_DATE = datetime.now()
UPDATE_FREQUENCY_DAYS = 30

# Vehicle categories
VEHICLE_CATEGORIES = {
    '2W': 'Two Wheeler',
    '3W': 'Three Wheeler', 
    '4W': 'Four Wheeler'
}

# Major manufacturers to track
MAJOR_MANUFACTURERS = [
    'HERO MOTOCORP LTD',
    'HONDA MOTORCYCLE & SCOOTER INDIA PVT LTD',
    'TVS MOTOR COMPANY LTD',
    'BAJAJ AUTO LTD',
    'MARUTI SUZUKI INDIA LTD',
    'HYUNDAI MOTOR INDIA LTD',
    'TATA MOTORS LTD',
    'MAHINDRA & MAHINDRA LTD',
    'TOYOTA KIRLOSKAR MOTOR PVT LTD',
    'FORD INDIA PVT LTD'
]

# Dashboard settings
DASHBOARD_TITLE = "Vehicle Registration Analytics Dashboard"
DASHBOARD_SUBTITLE = "Investor-Focused Insights into Indian Automotive Market"
DEFAULT_CHART_HEIGHT = 400
DEFAULT_CHART_WIDTH = 800

# Color schemes for charts
COLOR_SCHEME = {
    '2W': '#FF6B6B',
    '3W': '#4ECDC4', 
    '4W': '#45B7D1',
    'growth_positive': '#2ECC71',
    'growth_negative': '#E74C3C',
    'neutral': '#95A5A6'
}

# Database table names
DB_TABLES = {
    'vehicle_registrations': 'vehicle_registrations',
    'manufacturer_data': 'manufacturer_data',
    'processed_metrics': 'processed_metrics'
}

# API rate limiting
API_DELAY_SECONDS = 1
MAX_RETRIES = 3

# File formats
SUPPORTED_EXPORT_FORMATS = ['CSV', 'Excel', 'JSON']

# Logging configuration
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
