"""
Main Streamlit dashboard for Vehicle Registration Analytics
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import logging
from datetime import datetime, timedelta
from streamlit import rerun
import config
import utils
from data_processor import VehicleDataProcessor
from data_collector import VahanDataCollector

# Set up logging
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title=config.DASHBOARD_TITLE,
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .growth-positive {
        color: #2ECC71;
        font-weight: bold;
    }
    .growth-negative {
        color: #E74C3C;
        font-weight: bold;
    }
    .sidebar-info {
        background-color: #e8f4fd;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

class VehicleDashboard:
    """
    Main dashboard class for vehicle registration analytics
    """
    
    def __init__(self):
        self.processor = VehicleDataProcessor()
        self.data = None
        self.growth_metrics = None
        self.market_share = None
        self.summary_stats = None
        
    @st.cache_data
    def load_data(_self):
        """
        Load and process data with caching
        """
        try:
            # Try to load existing processed data
            _self.data = _self.processor.load_data()
            
            if _self.data is None or len(_self.data) == 0:
                st.warning("No data found. Generating sample data...")
                # Generate sample data if no data exists
                collector = VahanDataCollector()
                collector.collect_and_save_data()
                _self.data = _self.processor.load_data()
            
            # Process the data
            _self.data, _self.growth_metrics, _self.market_share, _self.summary_stats = _self.processor.process_all_data()
            
            return True
            
        except Exception as e:
            st.error(f"Failed to load data: {e}")
            logger.error(f"Data loading failed: {e}")
            return False
    
    def render_sidebar(self):
        """
        Render sidebar with filters and controls
        """
        st.sidebar.markdown('<div class="sidebar-info"><h3>🚗 Vehicle Analytics</h3><p>Investor-focused insights into Indian automotive market</p></div>', unsafe_allow_html=True)
        
        # Date range filter
        st.sidebar.subheader("📅 Date Range")
        if self.data is not None and 'date' in self.data.columns:
            min_date = self.data['date'].min().date()
            max_date = self.data['date'].max().date()
            
            date_range = st.sidebar.date_input(
                "Select Date Range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date
            )
        else:
            date_range = None
        
        # Vehicle category filter
        st.sidebar.subheader("🚙 Vehicle Categories")
        if self.data is not None:
            categories = ['All'] + list(self.data['vehicle_category'].unique())
            selected_categories = st.sidebar.multiselect(
                "Select Categories",
                categories,
                default=['All']
            )
        else:
            selected_categories = ['All']
        
        # Manufacturer filter
        st.sidebar.subheader("🏭 Manufacturers")
        if self.data is not None:
            top_manufacturers = self.data.groupby('manufacturer')['registrations'].sum().nlargest(15).index.tolist()
            manufacturers = ['All'] + top_manufacturers
            selected_manufacturers = st.sidebar.multiselect(
                "Select Manufacturers",
                manufacturers,
                default=['All']
            )
        else:
            selected_manufacturers = ['All']
        
        # State filter
        st.sidebar.subheader("🗺️ States")
        if self.data is not None:
            top_states = self.data.groupby('state')['registrations'].sum().nlargest(10).index.tolist()
            states = ['All'] + top_states
            selected_states = st.sidebar.multiselect(
                "Select States",
                states,
                default=['All']
            )
        else:
            selected_states = ['All']
        
# from streamlit import rerun   # make sure this is at the top of your file

# Data refresh button
        st.sidebar.subheader("🔄 Data Management")
        if st.sidebar.button("Refresh Data"):
            st.cache_data.clear()
            rerun()

        
        return {
            'date_range': date_range,
            'categories': selected_categories,
            'manufacturers': selected_manufacturers,
            'states': selected_states
        }
    
    def filter_data(self, filters):
        """
        Apply filters to the data
        """
        if self.data is None:
            return None
        
        filtered_data = self.data.copy()
        # Ensure 'date' column is datetime type
        if 'date' in filtered_data.columns and not pd.api.types.is_datetime64_any_dtype(filtered_data['date']):
            filtered_data['date'] = pd.to_datetime(filtered_data['date'])
        # Apply date filter
        if filters['date_range'] and len(filters['date_range']) == 2:
            start_date, end_date = filters['date_range']
            # Convert both sides to datetime.date for safe comparison
            start_date = pd.to_datetime(start_date).date()
            end_date = pd.to_datetime(end_date).date()
            filtered_data = filtered_data[
                (filtered_data['date'].dt.date >= start_date) &
                (filtered_data['date'].dt.date <= end_date)
            ]
        # Debug: Show filtered data shape and preview
        st.info(f"Filtered data rows: {len(filtered_data)}")
        st.dataframe(filtered_data.head(10))
        
        # Apply category filter
        if 'All' not in filters['categories'] and filters['categories']:
            filtered_data = filtered_data[filtered_data['vehicle_category'].isin(filters['categories'])]
        
        # Apply manufacturer filter
        if 'All' not in filters['manufacturers'] and filters['manufacturers']:
            filtered_data = filtered_data[filtered_data['manufacturer'].isin(filters['manufacturers'])]
        
        # Apply state filter
        if 'All' not in filters['states'] and filters['states']:
            filtered_data = filtered_data[filtered_data['state'].isin(filters['states'])]
        
        return filtered_data
    
    def render_key_metrics(self, data):
        """
        Render key metrics cards
        """
        if data is None or len(data) == 0:
            st.warning("No data available for selected filters")
            return
        
        col1, col2, col3, col4 = st.columns(4)
        
        # Total registrations
        total_registrations = data['registrations'].sum()
        with col1:
            st.metric(
                label="Total Registrations",
                value=utils.format_number(total_registrations),
                delta=None
            )
        
        # Average monthly registrations
        monthly_avg = data.groupby(['year', 'month'])['registrations'].sum().mean()
        with col2:
            st.metric(
                label="Avg Monthly Registrations",
                value=utils.format_number(monthly_avg),
                delta=None
            )
        
        # Number of manufacturers
        num_manufacturers = data['manufacturer'].nunique()
        with col3:
            st.metric(
                label="Active Manufacturers",
                value=num_manufacturers,
                delta=None
            )
        
        # Number of states
        num_states = data['state'].nunique()
        with col4:
            st.metric(
                label="States Covered",
                value=num_states,
                delta=None
            )
    
    def render_growth_analysis(self, data):
        """
        Render growth analysis charts
        """
        st.subheader("📈 Growth Analysis")
        
        if data is None or len(data) == 0:
            st.warning("No data available for growth analysis")
            return
        
        # YoY Growth by Category
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Year-over-Year Growth by Category**")
            
            # Calculate YoY growth
            monthly_data = data.groupby(['year', 'month', 'vehicle_category'])['registrations'].sum().reset_index()
            monthly_data['date'] = pd.to_datetime(monthly_data[['year', 'month']].assign(day=1))
            
            yoy_data = []
            for category in monthly_data['vehicle_category'].unique():
                cat_data = monthly_data[monthly_data['vehicle_category'] == category].sort_values('date')
                cat_data['yoy_growth'] = cat_data['registrations'].pct_change(periods=12) * 100
                yoy_data.append(cat_data)
            
            if yoy_data:
                yoy_df = pd.concat(yoy_data)
                yoy_df = yoy_df.dropna(subset=['yoy_growth'])
                
                if len(yoy_df) > 0:
                    fig = px.line(
                        yoy_df, 
                        x='date', 
                        y='yoy_growth', 
                        color='vehicle_category',
                        title="YoY Growth Trends",
                        color_discrete_map=config.COLOR_SCHEME
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Insufficient data for YoY growth calculation")
            else:
                st.info("No growth data available")
        
        with col2:
            st.markdown("**Recent Growth Rates**")
            
            # Calculate recent growth rates
            if len(monthly_data) > 12:
                recent_data = monthly_data.tail(24)  # Last 24 months
                growth_summary = []
                
                for category in recent_data['vehicle_category'].unique():
                    cat_recent = recent_data[recent_data['vehicle_category'] == category]
                    if len(cat_recent) >= 12:
                        latest_12m = cat_recent.tail(12)['registrations'].sum()
                        previous_12m = cat_recent.head(12)['registrations'].sum()
                        
                        if previous_12m > 0:
                            growth_rate = ((latest_12m - previous_12m) / previous_12m) * 100
                            growth_summary.append({
                                'Category': category,
                                'Growth Rate (%)': growth_rate,
                                'Latest 12M': latest_12m,
                                'Previous 12M': previous_12m
                            })
                
                if growth_summary:
                    growth_df = pd.DataFrame(growth_summary)
                    
                    # Create bar chart
                    fig = px.bar(
                        growth_df,
                        x='Category',
                        y='Growth Rate (%)',
                        title="12-Month Growth Rates",
                        color='Growth Rate (%)',
                        color_continuous_scale=['red', 'yellow', 'green']
                    )
                    fig.update_layout(height=400)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Display table
                    st.dataframe(growth_df.round(2))
                else:
                    st.info("Insufficient data for growth rate calculation")
            else:
                st.info("Need at least 24 months of data for growth analysis")
    
    def render_market_share_analysis(self, data):
        """
        Render market share analysis
        """
        st.subheader("🏆 Market Share Analysis")
        
        if data is None or len(data) == 0:
            st.warning("No data available for market share analysis")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Market Share by Manufacturer (Overall)**")
            
            # Calculate overall market share
            market_share = data.groupby('manufacturer')['registrations'].sum().reset_index()
            market_share['market_share_pct'] = (market_share['registrations'] / market_share['registrations'].sum()) * 100
            market_share = market_share.sort_values('market_share_pct', ascending=False).head(10)
            
            fig = px.pie(
                market_share,
                values='market_share_pct',
                names='manufacturer',
                title="Top 10 Manufacturers by Market Share"
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("**Market Share by Category**")
            
            # Calculate category-wise market share
            category_share = data.groupby('vehicle_category')['registrations'].sum().reset_index()
            category_share['market_share_pct'] = (category_share['registrations'] / category_share['registrations'].sum()) * 100
            
            fig = px.bar(
                category_share,
                x='vehicle_category',
                y='market_share_pct',
                title="Market Share by Vehicle Category",
                color='vehicle_category',
                color_discrete_map=config.COLOR_SCHEME
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        # Market share trends over time
        st.markdown("**Market Share Trends Over Time**")
        
        # Calculate monthly market share for top manufacturers
        monthly_data = data.groupby(['year', 'month', 'manufacturer'])['registrations'].sum().reset_index()
        monthly_data['date'] = pd.to_datetime(monthly_data[['year', 'month']].assign(day=1))
        
        # Get top 5 manufacturers
        top_manufacturers = data.groupby('manufacturer')['registrations'].sum().nlargest(5).index.tolist()
        
        trend_data = []
        for date in monthly_data['date'].unique():
            month_data = monthly_data[monthly_data['date'] == date]
            total_month = month_data['registrations'].sum()
            
            for manufacturer in top_manufacturers:
                mfg_data = month_data[month_data['manufacturer'] == manufacturer]
                if len(mfg_data) > 0:
                    market_share_pct = (mfg_data['registrations'].sum() / total_month) * 100
                else:
                    market_share_pct = 0
                
                trend_data.append({
                    'date': date,
                    'manufacturer': manufacturer,
                    'market_share_pct': market_share_pct
                })
        
        if trend_data:
            trend_df = pd.DataFrame(trend_data)
            
            fig = px.line(
                trend_df,
                x='date',
                y='market_share_pct',
                color='manufacturer',
                title="Market Share Trends - Top 5 Manufacturers"
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    def render_geographic_analysis(self, data):
        """
        Render geographic analysis
        """
        st.subheader("🗺️ Geographic Analysis")
        
        if data is None or len(data) == 0:
            st.warning("No data available for geographic analysis")
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Top States by Registrations**")
            
            state_data = data.groupby('state')['registrations'].sum().reset_index()
            state_data = state_data.sort_values('registrations', ascending=False).head(15)
            
            fig = px.bar(
                state_data,
                x='registrations',
                y='state',
                orientation='h',
                title="Top 15 States by Vehicle Registrations"
            )
            fig.update_layout(height=500)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("**State-wise Category Distribution**")
            
            state_category = data.groupby(['state', 'vehicle_category'])['registrations'].sum().reset_index()
            top_states = data.groupby('state')['registrations'].sum().nlargest(10).index.tolist()
            state_category = state_category[state_category['state'].isin(top_states)]
            
            fig = px.bar(
                state_category,
                x='state',
                y='registrations',
                color='vehicle_category',
                title="Vehicle Category Distribution - Top 10 States",
                color_discrete_map=config.COLOR_SCHEME
            )
            fig.update_layout(height=500, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
    
    def render_investment_insights(self, data):
        """
        Render investment insights and key findings
        """
        st.subheader("💡 Investment Insights")
        
        if data is None or len(data) == 0:
            st.warning("No data available for investment insights")
            return
        
        # Key insights based on data analysis
        insights = []
        
        # Market size insight
        total_registrations = data['registrations'].sum()
        insights.append(f"**Market Size**: The Indian automotive market shows {utils.format_number(total_registrations)} total registrations in the analyzed period.")
        
        # Category dominance
        category_share = data.groupby('vehicle_category')['registrations'].sum()
        dominant_category = category_share.idxmax()
        dominant_share = (category_share.max() / category_share.sum()) * 100
        insights.append(f"**Category Leadership**: {config.VEHICLE_CATEGORIES[dominant_category]} dominates with {dominant_share:.1f}% market share.")
        
        # Top manufacturer
        top_manufacturer = data.groupby('manufacturer')['registrations'].sum().idxmax()
        mfg_share = (data[data['manufacturer'] == top_manufacturer]['registrations'].sum() / total_registrations) * 100
        insights.append(f"**Market Leader**: {top_manufacturer} leads with {mfg_share:.1f}% overall market share.")
        
        # Geographic concentration
        top_state = data.groupby('state')['registrations'].sum().idxmax()
        state_share = (data[data['state'] == top_state]['registrations'].sum() / total_registrations) * 100
        insights.append(f"**Geographic Focus**: {top_state} represents {state_share:.1f}% of total registrations.")
        
        # Growth trends
        if len(data) > 12:
            recent_months = data['date'].nlargest(6).min()
            recent_data = data[data['date'] >= recent_months]
            older_data = data[data['date'] < recent_months]
            
            if len(older_data) > 0:
                recent_avg = recent_data.groupby(['year', 'month'])['registrations'].sum().mean()
                older_avg = older_data.groupby(['year', 'month'])['registrations'].sum().mean()
                growth_trend = ((recent_avg - older_avg) / older_avg) * 100
                
                trend_direction = "upward" if growth_trend > 0 else "downward"
                insights.append(f"**Recent Trend**: Market shows {trend_direction} momentum with {abs(growth_trend):.1f}% change in recent months.")
        
        # Display insights
        for i, insight in enumerate(insights, 1):
            st.markdown(f"{i}. {insight}")
        
        # Investment recommendations
        st.markdown("### 🎯 Investment Recommendations")
        
        recommendations = [
            "**Two-Wheeler Segment**: Continues to dominate the Indian market with strong rural and urban demand.",
            "**Electric Vehicle Opportunity**: Monitor EV adoption rates as government policies drive transition.",
            "**Regional Expansion**: Focus on high-growth states like Maharashtra, Tamil Nadu, and Karnataka.",
            "**Market Consolidation**: Top 5 manufacturers control majority market share - consider consolidation plays.",
            "**Seasonal Patterns**: Festival seasons show significant spikes - plan inventory and marketing accordingly."
        ]
        
        for recommendation in recommendations:
            st.markdown(f"• {recommendation}")
    
    def run(self):
        """
        Main method to run the dashboard
        """
        # Header
        st.markdown('<div class="main-header">🚗 Vehicle Registration Analytics Dashboard</div>', unsafe_allow_html=True)
        st.markdown('<div class="sub-header">Investor-Focused Insights into Indian Automotive Market</div>', unsafe_allow_html=True)
        
        # Load data
        if not self.load_data():
            st.error("Failed to load data. Please check the data source and try again.")
            return
        
        # Render sidebar and get filters
        filters = self.render_sidebar()
        
        # Filter data based on selections
        filtered_data = self.filter_data(filters)
        
        # Main dashboard content
        if filtered_data is not None and len(filtered_data) > 0:
            # Key metrics
            self.render_key_metrics(filtered_data)
            
            st.markdown("---")
            
            # Growth analysis
            self.render_growth_analysis(filtered_data)
            
            st.markdown("---")
            
            # Market share analysis
            self.render_market_share_analysis(filtered_data)
            
            st.markdown("---")
            
            # Geographic analysis
            self.render_geographic_analysis(filtered_data)
            
            st.markdown("---")
            
            # Investment insights
            self.render_investment_insights(filtered_data)
            
        else:
            st.warning("No data available for the selected filters. Please adjust your selection.")
        
        # Footer
        st.markdown("---")
        st.markdown("**Data Source**: Vahan Dashboard | **Built with**: Streamlit & Python | **For**: Investment Analysis")

def main():
    """
    Main function to run the Streamlit app
    """
    dashboard = VehicleDashboard()
    dashboard.run()

if __name__ == "__main__":
    main()
