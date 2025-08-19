"""
Utility functions for the Vehicle Registration Dashboard
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sqlite3
import logging
from typing import Dict, List, Tuple, Optional
import config

# Set up logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL), format=config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def calculate_yoy_growth(current_value: float, previous_value: float) -> float:
    """
    Calculate Year-over-Year growth percentage
    
    Args:
        current_value: Current period value
        previous_value: Previous year same period value
    
    Returns:
        YoY growth percentage
    """
    if previous_value == 0 or pd.isna(previous_value):
        return np.nan
    return ((current_value - previous_value) / previous_value) * 100

def calculate_qoq_growth(current_value: float, previous_value: float) -> float:
    """
    Calculate Quarter-over-Quarter growth percentage
    
    Args:
        current_value: Current quarter value
        previous_value: Previous quarter value
    
    Returns:
        QoQ growth percentage
    """
    if previous_value == 0 or pd.isna(previous_value):
        return np.nan
    return ((current_value - previous_value) / previous_value) * 100

def get_quarter_from_date(date: datetime) -> str:
    """
    Get quarter string from date (Q1, Q2, Q3, Q4)
    
    Args:
        date: Input date
    
    Returns:
        Quarter string (e.g., "2023-Q1")
    """
    quarter = (date.month - 1) // 3 + 1
    return f"{date.year}-Q{quarter}"

def get_financial_year(date: datetime) -> str:
    """
    Get financial year string (April to March)
    
    Args:
        date: Input date
    
    Returns:
        Financial year string (e.g., "FY2023-24")
    """
    if date.month >= 4:
        return f"FY{date.year}-{str(date.year + 1)[2:]}"
    else:
        return f"FY{date.year - 1}-{str(date.year)[2:]}"

def create_database_connection() -> sqlite3.Connection:
    """
    Create and return database connection
    
    Returns:
        SQLite database connection
    """
    try:
        conn = sqlite3.connect(config.DATABASE_PATH)
        logger.info(f"Database connection established: {config.DATABASE_PATH}")
        return conn
    except Exception as e:
        logger.error(f"Failed to connect to database: {e}")
        raise

def execute_query(query: str, params: Optional[Tuple] = None) -> pd.DataFrame:
    """
    Execute SQL query and return results as DataFrame
    
    Args:
        query: SQL query string
        params: Query parameters (optional)
    
    Returns:
        Query results as pandas DataFrame
    """
    try:
        conn = create_database_connection()
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        logger.info(f"Query executed successfully, returned {len(df)} rows")
        return df
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        raise

def save_dataframe_to_db(df: pd.DataFrame, table_name: str, if_exists: str = 'replace') -> None:
    """
    Save DataFrame to database table
    
    Args:
        df: DataFrame to save
        table_name: Target table name
        if_exists: What to do if table exists ('replace', 'append', 'fail')
    """
    try:
        conn = create_database_connection()
        df.to_sql(table_name, conn, if_exists=if_exists, index=False)
        conn.close()
        logger.info(f"DataFrame saved to table '{table_name}' with {len(df)} rows")
    except Exception as e:
        logger.error(f"Failed to save DataFrame to database: {e}")
        raise

def format_number(number: float, decimal_places: int = 2) -> str:
    """
    Format number with Indian numbering system (lakhs, crores)
    
    Args:
        number: Number to format
        decimal_places: Number of decimal places
    
    Returns:
        Formatted number string
    """
    if pd.isna(number):
        return "N/A"
    
    if abs(number) >= 10000000:  # 1 crore
        return f"{number/10000000:.{decimal_places}f}Cr"
    elif abs(number) >= 100000:  # 1 lakh
        return f"{number/100000:.{decimal_places}f}L"
    elif abs(number) >= 1000:  # 1 thousand
        return f"{number/1000:.{decimal_places}f}K"
    else:
        return f"{number:.{decimal_places}f}"

def format_percentage(percentage: float, decimal_places: int = 1) -> str:
    """
    Format percentage with appropriate sign and color coding
    
    Args:
        percentage: Percentage value
        decimal_places: Number of decimal places
    
    Returns:
        Formatted percentage string
    """
    if pd.isna(percentage):
        return "N/A"
    
    sign = "+" if percentage > 0 else ""
    return f"{sign}{percentage:.{decimal_places}f}%"

def get_color_for_growth(growth_rate: float) -> str:
    """
    Get color code based on growth rate
    
    Args:
        growth_rate: Growth rate percentage
    
    Returns:
        Color code string
    """
    if pd.isna(growth_rate):
        return config.COLOR_SCHEME['neutral']
    elif growth_rate > 0:
        return config.COLOR_SCHEME['growth_positive']
    elif growth_rate < 0:
        return config.COLOR_SCHEME['growth_negative']
    else:
        return config.COLOR_SCHEME['neutral']

def validate_date_range(start_date: datetime, end_date: datetime) -> bool:
    """
    Validate date range inputs
    
    Args:
        start_date: Start date
        end_date: End date
    
    Returns:
        True if valid, False otherwise
    """
    if start_date >= end_date:
        logger.warning("Start date must be before end date")
        return False
    
    if end_date > datetime.now():
        logger.warning("End date cannot be in the future")
        return False
    
    return True

def clean_manufacturer_name(name: str) -> str:
    """
    Clean and standardize manufacturer names
    
    Args:
        name: Raw manufacturer name
    
    Returns:
        Cleaned manufacturer name
    """
    if pd.isna(name):
        return "Unknown"
    
    # Convert to uppercase and strip whitespace
    cleaned = str(name).upper().strip()
    
    # Common replacements for standardization
    replacements = {
        'PVT LTD': 'PVT LTD',
        'PRIVATE LIMITED': 'PVT LTD',
        'LIMITED': 'LTD',
        '&': '&',
        'INDIA': 'INDIA'
    }
    
    for old, new in replacements.items():
        cleaned = cleaned.replace(old, new)
    
    return cleaned

def aggregate_by_time_period(df: pd.DataFrame, date_column: str, 
                           value_column: str, period: str = 'M') -> pd.DataFrame:
    """
    Aggregate data by time period
    
    Args:
        df: Input DataFrame
        date_column: Name of date column
        value_column: Name of value column to aggregate
        period: Time period ('M' for month, 'Q' for quarter, 'Y' for year)
    
    Returns:
        Aggregated DataFrame
    """
    try:
        df[date_column] = pd.to_datetime(df[date_column])
        df.set_index(date_column, inplace=True)
        
        aggregated = df[value_column].resample(period).sum().reset_index()
        logger.info(f"Data aggregated by {period}, resulting in {len(aggregated)} periods")
        
        return aggregated
    except Exception as e:
        logger.error(f"Aggregation failed: {e}")
        raise

def calculate_market_share(df: pd.DataFrame, manufacturer_column: str, 
                         value_column: str) -> pd.DataFrame:
    """
    Calculate market share for manufacturers
    
    Args:
        df: Input DataFrame
        manufacturer_column: Name of manufacturer column
        value_column: Name of value column
    
    Returns:
        DataFrame with market share calculations
    """
    try:
        total = df[value_column].sum()
        market_share = df.groupby(manufacturer_column)[value_column].sum().reset_index()
        market_share['market_share_pct'] = (market_share[value_column] / total) * 100
        market_share = market_share.sort_values('market_share_pct', ascending=False)
        
        logger.info(f"Market share calculated for {len(market_share)} manufacturers")
        return market_share
    except Exception as e:
        logger.error(f"Market share calculation failed: {e}")
        raise

def get_top_n_manufacturers(df: pd.DataFrame, n: int = 10) -> List[str]:
    """
    Get top N manufacturers by registration volume
    
    Args:
        df: DataFrame with manufacturer data
        n: Number of top manufacturers to return
    
    Returns:
        List of top manufacturer names
    """
    try:
        top_manufacturers = df.nlargest(n, 'registrations')['manufacturer'].tolist()
        logger.info(f"Retrieved top {n} manufacturers")
        return top_manufacturers
    except Exception as e:
        logger.error(f"Failed to get top manufacturers: {e}")
        return []

def export_data(df: pd.DataFrame, filename: str, format_type: str = 'CSV') -> str:
    """
    Export DataFrame to specified format
    
    Args:
        df: DataFrame to export
        filename: Output filename (without extension)
        format_type: Export format ('CSV', 'Excel', 'JSON')
    
    Returns:
        Full path of exported file
    """
    try:
        if format_type.upper() == 'CSV':
            filepath = f"{config.PROCESSED_DATA_DIR}/{filename}.csv"
            df.to_csv(filepath, index=False)
        elif format_type.upper() == 'EXCEL':
            filepath = f"{config.PROCESSED_DATA_DIR}/{filename}.xlsx"
            df.to_excel(filepath, index=False)
        elif format_type.upper() == 'JSON':
            filepath = f"{config.PROCESSED_DATA_DIR}/{filename}.json"
            df.to_json(filepath, orient='records', date_format='iso')
        else:
            raise ValueError(f"Unsupported format: {format_type}")
        
        logger.info(f"Data exported to {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Export failed: {e}")
        raise
