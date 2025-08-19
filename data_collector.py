"""
Data collection module for scraping vehicle registration data from Vahan Dashboard
"""

import requests
import pandas as pd
import numpy as np
from bs4 import BeautifulSoup
import time
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os
import config
import utils

# Set up logging
logger = logging.getLogger(__name__)

class VahanDataCollector:
    """
    Class to handle data collection from Vahan Dashboard
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def generate_sample_data(self) -> pd.DataFrame:
        """
        Generate sample vehicle registration data for demonstration
        This simulates real Vahan data structure and patterns
        
        Returns:
            DataFrame with sample vehicle registration data
        """
        logger.info("Generating sample vehicle registration data...")
        
        # Date range for sample data
        start_date = datetime(2020, 1, 1)
        end_date = datetime(2024, 1, 1)
        
        # Generate monthly data points
        date_range = pd.date_range(start=start_date, end=end_date, freq='M')
        
        # Sample data structure
        data = []
        
        # Vehicle categories and their base registration numbers
        vehicle_categories = {
            '2W': {'base': 1500000, 'growth_rate': 0.08, 'volatility': 0.15},
            '3W': {'base': 50000, 'growth_rate': 0.12, 'volatility': 0.25},
            '4W': {'base': 300000, 'growth_rate': 0.06, 'volatility': 0.20}
        }
        
        # Major manufacturers and their market shares
        manufacturers = {
            '2W': {
                'HERO MOTOCORP LTD': 0.35,
                'HONDA MOTORCYCLE & SCOOTER INDIA PVT LTD': 0.25,
                'TVS MOTOR COMPANY LTD': 0.15,
                'BAJAJ AUTO LTD': 0.20,
                'OTHERS': 0.05
            },
            '3W': {
                'BAJAJ AUTO LTD': 0.45,
                'TVS MOTOR COMPANY LTD': 0.25,
                'MAHINDRA & MAHINDRA LTD': 0.15,
                'PIAGGIO VEHICLES PVT LTD': 0.10,
                'OTHERS': 0.05
            },
            '4W': {
                'MARUTI SUZUKI INDIA LTD': 0.40,
                'HYUNDAI MOTOR INDIA LTD': 0.18,
                'TATA MOTORS LTD': 0.12,
                'MAHINDRA & MAHINDRA LTD': 0.08,
                'TOYOTA KIRLOSKAR MOTOR PVT LTD': 0.06,
                'OTHERS': 0.16
            }
        }
        
        # Indian states for geographic distribution
        states = [
            'UTTAR PRADESH', 'MAHARASHTRA', 'TAMIL NADU', 'KARNATAKA', 
            'GUJARAT', 'RAJASTHAN', 'WEST BENGAL', 'MADHYA PRADESH',
            'HARYANA', 'PUNJAB', 'KERALA', 'ODISHA', 'TELANGANA',
            'BIHAR', 'ASSAM', 'JHARKHAND', 'CHHATTISGARH', 'DELHI'
        ]
        
        # Generate data for each month
        for i, date in enumerate(date_range):
            month_factor = 1 + 0.1 * np.sin(2 * np.pi * date.month / 12)  # Seasonal variation
            
            for category, cat_data in vehicle_categories.items():
                # Calculate base registrations with growth and seasonality
                months_elapsed = i
                growth_factor = (1 + cat_data['growth_rate'] / 12) ** months_elapsed
                seasonal_factor = month_factor
                volatility_factor = 1 + np.random.normal(0, cat_data['volatility'])
                
                base_registrations = int(cat_data['base'] * growth_factor * seasonal_factor * volatility_factor)
                
                # Distribute among manufacturers
                for manufacturer, market_share in manufacturers[category].items():
                    manufacturer_registrations = int(base_registrations * market_share)
                    
                    # Distribute among states
                    for state in states:
                        # State-wise distribution (some states have higher registration rates)
                        state_factors = {
                            'UTTAR PRADESH': 0.15, 'MAHARASHTRA': 0.12, 'TAMIL NADU': 0.08,
                            'KARNATAKA': 0.07, 'GUJARAT': 0.06, 'RAJASTHAN': 0.06,
                            'WEST BENGAL': 0.05, 'MADHYA PRADESH': 0.05, 'HARYANA': 0.04,
                            'PUNJAB': 0.04, 'KERALA': 0.03, 'ODISHA': 0.03, 'TELANGANA': 0.03,
                            'BIHAR': 0.03, 'ASSAM': 0.02, 'JHARKHAND': 0.02, 'CHHATTISGARH': 0.02,
                            'DELHI': 0.02
                        }
                        
                        state_factor = state_factors.get(state, 0.01)
                        state_registrations = int(manufacturer_registrations * state_factor)
                        
                        if state_registrations > 0:  # Only add non-zero registrations
                            data.append({
                                'date': date,
                                'year': date.year,
                                'month': date.month,
                                'quarter': utils.get_quarter_from_date(date),
                                'financial_year': utils.get_financial_year(date),
                                'state': state,
                                'vehicle_category': category,
                                'manufacturer': manufacturer,
                                'registrations': state_registrations,
                                'created_at': datetime.now()
                            })
        
        df = pd.DataFrame(data)
        logger.info(f"Generated {len(df)} sample data records")
        
        return df
    
    def collect_real_data(self) -> Optional[pd.DataFrame]:
        """
        Attempt to collect real data from Vahan Dashboard
        Note: This is a placeholder for actual web scraping implementation
        
        Returns:
            DataFrame with real data if successful, None otherwise
        """
        logger.info("Attempting to collect real data from Vahan Dashboard...")
        
        try:
            # This would contain actual web scraping logic
            # For now, we'll return None and use sample data
            logger.warning("Real data collection not implemented yet. Using sample data.")
            return None
            
        except Exception as e:
            logger.error(f"Failed to collect real data: {e}")
            return None
    
    def save_raw_data(self, df: pd.DataFrame, filename: str = None) -> str:
        """
        Save raw data to file
        
        Args:
            df: DataFrame to save
            filename: Optional filename (auto-generated if not provided)
        
        Returns:
            Path to saved file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"vahan_raw_data_{timestamp}.csv"
        
        filepath = os.path.join(config.RAW_DATA_DIR, filename)
        df.to_csv(filepath, index=False)
        logger.info(f"Raw data saved to {filepath}")
        
        return filepath
    
    def collect_and_save_data(self) -> str:
        """
        Main method to collect and save vehicle registration data
        
        Returns:
            Path to saved data file
        """
        logger.info("Starting data collection process...")
        
        # Try to collect real data first
        df = self.collect_real_data()
        
        # If real data collection fails, use sample data
        if df is None:
            logger.info("Using sample data for demonstration")
            df = self.generate_sample_data()
        
        # Save raw data
        filepath = self.save_raw_data(df)
        
        # Also save to database
        utils.save_dataframe_to_db(df, config.DB_TABLES['vehicle_registrations'])
        
        logger.info("Data collection completed successfully")
        return filepath

def main():
    """
    Main function to run data collection
    """
    try:
        # Create directories if they don't exist
        os.makedirs(config.RAW_DATA_DIR, exist_ok=True)
        os.makedirs(config.PROCESSED_DATA_DIR, exist_ok=True)
        
        # Initialize collector and collect data
        collector = VahanDataCollector()
        filepath = collector.collect_and_save_data()
        
        print(f"Data collection completed. Data saved to: {filepath}")
        print("You can now run the dashboard with: streamlit run dashboard.py")
        
    except Exception as e:
        logger.error(f"Data collection failed: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
