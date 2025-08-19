"""
Test cases for data processor module
"""

import unittest
import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_processor import VehicleDataProcessor
import utils

class TestVehicleDataProcessor(unittest.TestCase):
    """
    Test cases for VehicleDataProcessor class
    """
    
    def setUp(self):
        """
        Set up test data
        """
        self.processor = VehicleDataProcessor()
        
        # Create sample test data
        self.sample_data = pd.DataFrame({
            'date': pd.date_range('2023-01-01', periods=12, freq='M'),
            'year': [2023] * 12,
            'month': list(range(1, 13)),
            'state': ['MAHARASHTRA'] * 12,
            'vehicle_category': ['2W'] * 6 + ['4W'] * 6,
            'manufacturer': ['HERO MOTOCORP LTD'] * 12,
            'registrations': [100000 + i * 1000 for i in range(12)]
        })
    
    def test_clean_data(self):
        """
        Test data cleaning functionality
        """
        # Add some dirty data
        dirty_data = self.sample_data.copy()
        dirty_data.loc[0, 'manufacturer'] = '  hero motocorp ltd  '
        dirty_data.loc[1, 'state'] = 'maharashtra'
        dirty_data.loc[2, 'registrations'] = -100  # Invalid registration
        
        cleaned_data = self.processor.clean_data(dirty_data)
        
        # Check if manufacturer name is cleaned
        self.assertEqual(cleaned_data.loc[0, 'manufacturer'], 'HERO MOTOCORP LTD')
        
        # Check if state name is standardized
        self.assertEqual(cleaned_data.loc[1, 'state'], 'MAHARASHTRA')
        
        # Check if invalid registrations are removed
        self.assertNotIn(-100, cleaned_data['registrations'].values)
    
    def test_calculate_growth_metrics(self):
        """
        Test growth metrics calculation
        """
        growth_data = self.processor.calculate_growth_metrics(self.sample_data)
        
        # Should return a DataFrame
        self.assertIsInstance(growth_data, pd.DataFrame)
        
        # Should have growth columns if data is sufficient
        if len(growth_data) > 0:
            self.assertIn('yoy_growth', growth_data.columns)
    
    def test_calculate_market_share(self):
        """
        Test market share calculation
        """
        market_share_data = self.processor.calculate_market_share(self.sample_data)
        
        # Should return a DataFrame
        self.assertIsInstance(market_share_data, pd.DataFrame)
        
        # Market share percentages should sum to 100 for each category/time period
        if len(market_share_data) > 0:
            self.assertIn('market_share_pct', market_share_data.columns)
    
    def test_generate_summary_statistics(self):
        """
        Test summary statistics generation
        """
        stats = self.processor.generate_summary_statistics(self.sample_data)
        
        # Should return a dictionary
        self.assertIsInstance(stats, dict)
        
        # Should contain key statistics
        self.assertIn('total_records', stats)
        self.assertIn('total_registrations', stats)
        self.assertIn('by_category', stats)

class TestUtilityFunctions(unittest.TestCase):
    """
    Test cases for utility functions
    """
    
    def test_calculate_yoy_growth(self):
        """
        Test YoY growth calculation
        """
        # Test normal case
        growth = utils.calculate_yoy_growth(110, 100)
        self.assertEqual(growth, 10.0)
        
        # Test zero previous value
        growth = utils.calculate_yoy_growth(100, 0)
        self.assertTrue(pd.isna(growth))
        
        # Test negative growth
        growth = utils.calculate_yoy_growth(90, 100)
        self.assertEqual(growth, -10.0)
    
    def test_format_number(self):
        """
        Test number formatting
        """
        # Test crore formatting
        formatted = utils.format_number(15000000)
        self.assertEqual(formatted, '1.50Cr')
        
        # Test lakh formatting
        formatted = utils.format_number(500000)
        self.assertEqual(formatted, '5.00L')
        
        # Test thousand formatting
        formatted = utils.format_number(5000)
        self.assertEqual(formatted, '5.00K')
    
    def test_get_quarter_from_date(self):
        """
        Test quarter extraction from date
        """
        # Test Q1
        quarter = utils.get_quarter_from_date(datetime(2023, 2, 15))
        self.assertEqual(quarter, '2023-Q1')
        
        # Test Q4
        quarter = utils.get_quarter_from_date(datetime(2023, 12, 15))
        self.assertEqual(quarter, '2023-Q4')
    
    def test_get_financial_year(self):
        """
        Test financial year calculation
        """
        # Test April onwards (new FY)
        fy = utils.get_financial_year(datetime(2023, 4, 15))
        self.assertEqual(fy, 'FY2023-24')
        
        # Test before April (previous FY)
        fy = utils.get_financial_year(datetime(2023, 2, 15))
        self.assertEqual(fy, 'FY2022-23')

if __name__ == '__main__':
    unittest.main()
