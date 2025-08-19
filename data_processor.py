"""
Data processing module for cleaning and analyzing vehicle registration data
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import config
import utils

# Set up logging
logger = logging.getLogger(__name__)

class VehicleDataProcessor:
    """
    Class to handle data processing and analysis for vehicle registration data
    """
    
    def __init__(self):
        self.raw_data = None
        self.processed_data = None
        
    def load_data(self, source: str = 'database') -> pd.DataFrame:
        """
        Load data from database or file
        
        Args:
            source: Data source ('database' or file path)
        
        Returns:
            Loaded DataFrame
        """
        try:
            if source == 'database':
                query = f"SELECT * FROM {config.DB_TABLES['vehicle_registrations']}"
                df = utils.execute_query(query)
            else:
                df = pd.read_csv(source)
            
            logger.info(f"Loaded {len(df)} records from {source}")
            self.raw_data = df
            return df
            
        except Exception as e:
            logger.error(f"Failed to load data: {e}")
            raise
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and standardize the raw data
        
        Args:
            df: Raw DataFrame
        
        Returns:
            Cleaned DataFrame
        """
        logger.info("Starting data cleaning process...")
        
        # Make a copy to avoid modifying original data
        cleaned_df = df.copy()
        
        # Convert date columns
        if 'date' in cleaned_df.columns:
            cleaned_df['date'] = pd.to_datetime(cleaned_df['date'])
        
        # Clean manufacturer names
        if 'manufacturer' in cleaned_df.columns:
            cleaned_df['manufacturer'] = cleaned_df['manufacturer'].apply(utils.clean_manufacturer_name)
        
        # Clean state names
        if 'state' in cleaned_df.columns:
            cleaned_df['state'] = cleaned_df['state'].str.upper().str.strip()
        
        # Ensure registrations is numeric
        if 'registrations' in cleaned_df.columns:
            cleaned_df['registrations'] = pd.to_numeric(cleaned_df['registrations'], errors='coerce')
            cleaned_df = cleaned_df.dropna(subset=['registrations'])
        
        # Remove duplicate records
        initial_count = len(cleaned_df)
        cleaned_df = cleaned_df.drop_duplicates()
        final_count = len(cleaned_df)
        
        if initial_count != final_count:
            logger.info(f"Removed {initial_count - final_count} duplicate records")
        
        # Filter out invalid data
        cleaned_df = cleaned_df[cleaned_df['registrations'] > 0]
        
        logger.info(f"Data cleaning completed. Final dataset: {len(cleaned_df)} records")
        return cleaned_df
    
    def calculate_growth_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate YoY and QoQ growth metrics
        
        Args:
            df: Cleaned DataFrame
        
        Returns:
            DataFrame with growth metrics
        """
        logger.info("Calculating growth metrics...")
        
        # Ensure data is sorted by date
        df = df.sort_values('date')
        
        # Group by relevant dimensions for growth calculations
        growth_data = []
        
        # Calculate growth by vehicle category
        for category in df['vehicle_category'].unique():
            cat_data = df[df['vehicle_category'] == category].copy()
            
            # Monthly aggregation
            monthly_data = cat_data.groupby(['year', 'month'])['registrations'].sum().reset_index()
            monthly_data['date'] = pd.to_datetime(monthly_data[['year', 'month']].assign(day=1))
            monthly_data = monthly_data.sort_values('date')
            
            # Calculate YoY growth
            monthly_data['yoy_growth'] = monthly_data['registrations'].pct_change(periods=12) * 100
            
            # Calculate QoQ growth (quarterly data)
            quarterly_data = cat_data.groupby('quarter')['registrations'].sum().reset_index()
            quarterly_data = quarterly_data.sort_values('quarter')
            quarterly_data['qoq_growth'] = quarterly_data['registrations'].pct_change() * 100
            
            # Add category information
            monthly_data['vehicle_category'] = category
            monthly_data['metric_type'] = 'monthly'
            
            growth_data.append(monthly_data)
        
        # Calculate growth by manufacturer
        for manufacturer in df['manufacturer'].unique():
            if manufacturer != 'OTHERS':  # Focus on major manufacturers
                mfg_data = df[df['manufacturer'] == manufacturer].copy()
                
                # Monthly aggregation
                monthly_data = mfg_data.groupby(['year', 'month'])['registrations'].sum().reset_index()
                monthly_data['date'] = pd.to_datetime(monthly_data[['year', 'month']].assign(day=1))
                monthly_data = monthly_data.sort_values('date')
                
                # Calculate YoY growth
                monthly_data['yoy_growth'] = monthly_data['registrations'].pct_change(periods=12) * 100
                
                # Add manufacturer information
                monthly_data['manufacturer'] = manufacturer
                monthly_data['metric_type'] = 'manufacturer_monthly'
                
                growth_data.append(monthly_data)
        
        # Combine all growth data
        if growth_data:
            growth_df = pd.concat(growth_data, ignore_index=True)
            logger.info(f"Growth metrics calculated for {len(growth_df)} data points")
            return growth_df
        else:
            logger.warning("No growth data calculated")
            return pd.DataFrame()
    
    def calculate_market_share(self, df: pd.DataFrame, time_period: str = 'yearly') -> pd.DataFrame:
        """
        Calculate market share by manufacturer and category
        
        Args:
            df: Input DataFrame
            time_period: Time period for aggregation ('monthly', 'quarterly', 'yearly')
        
        Returns:
            DataFrame with market share data
        """
        logger.info(f"Calculating market share for {time_period} periods...")
        
        market_share_data = []
        
        # Group by time period
        if time_period == 'yearly':
            time_groups = df.groupby(['year', 'vehicle_category', 'manufacturer'])
        elif time_period == 'quarterly':
            time_groups = df.groupby(['quarter', 'vehicle_category', 'manufacturer'])
        else:  # monthly
            time_groups = df.groupby(['year', 'month', 'vehicle_category', 'manufacturer'])
        
        # Calculate registrations by group
        grouped_data = time_groups['registrations'].sum().reset_index()
        
        # Calculate market share within each category and time period
        for category in grouped_data['vehicle_category'].unique():
            cat_data = grouped_data[grouped_data['vehicle_category'] == category]
            
            if time_period == 'yearly':
                for year in cat_data['year'].unique():
                    year_data = cat_data[cat_data['year'] == year]
                    total_registrations = year_data['registrations'].sum()
                    
                    year_data = year_data.copy()
                    year_data['market_share_pct'] = (year_data['registrations'] / total_registrations) * 100
                    year_data['time_period'] = year
                    
                    market_share_data.append(year_data)
            
            elif time_period == 'quarterly':
                for quarter in cat_data['quarter'].unique():
                    quarter_data = cat_data[cat_data['quarter'] == quarter]
                    total_registrations = quarter_data['registrations'].sum()
                    
                    quarter_data = quarter_data.copy()
                    quarter_data['market_share_pct'] = (quarter_data['registrations'] / total_registrations) * 100
                    quarter_data['time_period'] = quarter
                    
                    market_share_data.append(quarter_data)
        
        if market_share_data:
            market_share_df = pd.concat(market_share_data, ignore_index=True)
            logger.info(f"Market share calculated for {len(market_share_df)} data points")
            return market_share_df
        else:
            logger.warning("No market share data calculated")
            return pd.DataFrame()
    
    def generate_summary_statistics(self, df: pd.DataFrame) -> Dict:
        """
        Generate summary statistics for the dataset
        
        Args:
            df: Input DataFrame
        
        Returns:
            Dictionary with summary statistics
        """
        logger.info("Generating summary statistics...")
        
        stats = {}
        
        # Overall statistics
        stats['total_records'] = len(df)
        stats['date_range'] = {
            'start': df['date'].min().strftime('%Y-%m-%d') if 'date' in df.columns else 'N/A',
            'end': df['date'].max().strftime('%Y-%m-%d') if 'date' in df.columns else 'N/A'
        }
        stats['total_registrations'] = df['registrations'].sum()
        
        # Category-wise statistics
        stats['by_category'] = {}
        for category in df['vehicle_category'].unique():
            cat_data = df[df['vehicle_category'] == category]
            stats['by_category'][category] = {
                'total_registrations': cat_data['registrations'].sum(),
                'percentage_of_total': (cat_data['registrations'].sum() / df['registrations'].sum()) * 100,
                'avg_monthly_registrations': cat_data.groupby(['year', 'month'])['registrations'].sum().mean()
            }
        
        # Top manufacturers
        stats['top_manufacturers'] = df.groupby('manufacturer')['registrations'].sum().nlargest(10).to_dict()
        
        # State-wise statistics
        stats['top_states'] = df.groupby('state')['registrations'].sum().nlargest(10).to_dict()
        
        # Recent trends (last 12 months)
        if 'date' in df.columns:
            recent_date = df['date'].max()
            twelve_months_ago = recent_date - timedelta(days=365)
            recent_data = df[df['date'] > twelve_months_ago]
            
            stats['recent_trends'] = {
                'total_registrations_last_12m': recent_data['registrations'].sum(),
                'avg_monthly_registrations_last_12m': recent_data.groupby(['year', 'month'])['registrations'].sum().mean()
            }
        
        logger.info("Summary statistics generated successfully")
        return stats
    
    def process_all_data(self) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict]:
        """
        Main processing pipeline - clean data, calculate metrics, and generate insights
        
        Returns:
            Tuple of (cleaned_data, growth_metrics, market_share, summary_stats)
        """
        logger.info("Starting complete data processing pipeline...")
        
        # Load data if not already loaded
        if self.raw_data is None:
            self.load_data()
        
        # Clean the data
        cleaned_data = self.clean_data(self.raw_data)
        
        # Calculate growth metrics
        growth_metrics = self.calculate_growth_metrics(cleaned_data)
        
        # Calculate market share
        market_share = self.calculate_market_share(cleaned_data)
        
        # Generate summary statistics
        summary_stats = self.generate_summary_statistics(cleaned_data)
        
        # Save processed data to database
        utils.save_dataframe_to_db(cleaned_data, 'processed_vehicle_data')
        utils.save_dataframe_to_db(growth_metrics, 'growth_metrics')
        utils.save_dataframe_to_db(market_share, 'market_share_data')
        
        self.processed_data = cleaned_data
        
        logger.info("Data processing pipeline completed successfully")
        return cleaned_data, growth_metrics, market_share, summary_stats

def main():
    """
    Main function to run data processing
    """
    try:
        processor = VehicleDataProcessor()
        cleaned_data, growth_metrics, market_share, summary_stats = processor.process_all_data()
        
        print("Data processing completed successfully!")
        print(f"Processed {len(cleaned_data)} records")
        print(f"Generated {len(growth_metrics)} growth metric data points")
        print(f"Generated {len(market_share)} market share data points")
        print("\nSummary Statistics:")
        print(f"Total Registrations: {utils.format_number(summary_stats['total_registrations'])}")
        print(f"Date Range: {summary_stats['date_range']['start']} to {summary_stats['date_range']['end']}")
        
    except Exception as e:
        logger.error(f"Data processing failed: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
