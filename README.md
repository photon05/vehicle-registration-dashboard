# Vehicle Registration Dashboard

An interactive dashboard for analyzing vehicle registration data from the Vahan Dashboard with an investor's perspective.

## Overview

This dashboard provides comprehensive insights into vehicle registration trends across India, focusing on:
- Vehicle type-wise analysis (2W/3W/4W)
- Manufacturer-wise registration data
- Year-over-Year (YoY) and Quarter-over-Quarter (QoQ) growth metrics
- Investment-focused insights and trends

## Features

- **Interactive Filters**: Date range selection, vehicle category, and manufacturer filters
- **Growth Analytics**: YoY and QoQ growth calculations for all metrics
- **Visual Analytics**: Comprehensive charts and graphs showing trends and percentage changes
- **Investor Insights**: Key metrics and trends relevant for investment decisions
- **Real-time Data**: Integration with Vahan Dashboard public data

## Tech Stack

- **Backend**: Python 3.8+
- **Dashboard**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly, Matplotlib
- **Data Storage**: SQLite (for processed data)
- **Web Scraping**: Requests, BeautifulSoup4

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd vehicle-registration-dashboard
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run data collection (first time setup):
```bash
python data_collector.py
```

5. Launch the dashboard:
```bash
streamlit run dashboard.py
```

6. Open your browser and navigate to `http://localhost:8501`

## Data Sources

- **Primary**: Vahan Dashboard (https://vahan.parivahan.gov.in/vahan4dashboard/)
- **Data Types**: Vehicle registration statistics by state, manufacturer, and category
- **Update Frequency**: Monthly (manual refresh required)

## Data Assumptions

1. **Data Completeness**: Assumes Vahan data represents the majority of vehicle registrations in India
2. **Categorization**: 
   - 2W: Two-wheelers (motorcycles, scooters)
   - 3W: Three-wheelers (auto-rickshaws, commercial vehicles)
   - 4W: Four-wheelers (cars, commercial vehicles)
3. **Time Periods**: Financial year basis (April-March) for annual calculations
4. **Growth Calculations**: 
   - YoY: Comparison with same period previous year
   - QoQ: Comparison with previous quarter

## Project Structure

```
vehicle-registration-dashboard/
├── README.md
├── requirements.txt
├── dashboard.py              # Main Streamlit dashboard
├── data_collector.py         # Data scraping and collection
├── data_processor.py         # Data cleaning and processing
├── utils.py                  # Utility functions
├── config.py                 # Configuration settings
├── data/
│   ├── raw/                  # Raw scraped data
│   ├── processed/            # Cleaned and processed data
│   └── database.db           # SQLite database
├── assets/
│   └── images/               # Dashboard images and icons
└── tests/
    └── test_data_processor.py
```

## Key Metrics Tracked

### Vehicle Categories
- Two-wheeler registrations and growth
- Three-wheeler registrations and growth  
- Four-wheeler registrations and growth

### Manufacturer Analysis
- Market share by manufacturer
- Registration trends by brand
- Growth rates and market dynamics

### Geographic Analysis
- State-wise registration data
- Regional growth patterns
- Market penetration analysis

## Feature Roadmap

### Phase 1 (Current)
- [x] Basic dashboard with filtering
- [x] YoY and QoQ growth calculations
- [x] Vehicle category analysis
- [x] Manufacturer-wise insights

### Phase 2 (Future Enhancements)
- [ ] Predictive analytics for future registrations
- [ ] Advanced geographic mapping
- [ ] Export functionality for reports
- [ ] API integration for real-time data
- [ ] Mobile-responsive design

### Phase 3 (Advanced Features)
- [ ] Machine learning models for trend prediction
- [ ] Comparative analysis with economic indicators
- [ ] Integration with stock market data
- [ ] Advanced investor portfolio insights

## Investment Insights

Key findings from the data analysis:
1. **Electric Vehicle Growth**: Significant uptick in EV registrations
2. **Regional Patterns**: Urban vs rural adoption rates
3. **Seasonal Trends**: Festival and policy-driven spikes
4. **Market Leaders**: Dominant manufacturers and emerging players

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit your changes (`git commit -am 'Add new feature'`)
4. Push to the branch (`git push origin feature/new-feature`)
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contact

For questions or suggestions, please open an issue on GitHub.

---

**Note**: This dashboard is built for educational and analytical purposes. Investment decisions should not be made solely based on this data.
