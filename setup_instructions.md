# Personal Finance Analytics Dashboard - Setup Instructions

## Overview
This application provides comprehensive Big Data analytics for personal finance tracking with MongoDB backend and interactive GUI dashboard.

## Prerequisites

### 1. Python Environment
- Python 3.8 or higher
- pip package manager

### 2. MongoDB Installation
- MongoDB Community Server 4.4 or higher
- MongoDB should be running on localhost:27017 (default)

#### MongoDB Installation Options:

**Windows:**
1. Download MongoDB Community Server from https://www.mongodb.com/try/download/community
2. Run the installer and follow setup wizard
3. Start MongoDB service: `net start MongoDB`

**macOS (using Homebrew):**
```bash
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb/brew/mongodb-community
```

**Linux (Ubuntu/Debian):**
```bash
wget -qO - https://www.mongodb.org/static/pgp/server-4.4.asc | sudo apt-key add -
echo "deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu focal/mongodb-org/4.4 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-4.4.list
sudo apt-get update
sudo apt-get install -y mongodb-org
sudo systemctl start mongod
```

## Installation Steps

### 1. Clone or Download Project Files
Ensure you have all the following files in your project directory:
- `main_gui.py` - Main GUI application
- `database_manager.py` - MongoDB operations
- `data_visualizer.py` - Chart and graph generation
- `config.py` - Configuration settings
- `requirements.txt` - Python dependencies
- `personal_finance_tracker_dataset.csv` - Sample data

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Verify MongoDB Connection
Ensure MongoDB is running:
```bash
# Check if MongoDB is running
mongo --eval "db.adminCommand('ping')"
```

### 4. Run the Application
```bash
python main_gui.py
```

## Application Usage

### Initial Setup
1. **Start the Application**: Run `python main_gui.py`
2. **Connect to Database**: Click "Connect to MongoDB" button
3. **Import Data**: Use "Import CSV Data" to load your financial dataset

### Key Features

#### Dashboard Overview
- Total users and records statistics
- Fraud detection rates
- Financial health distribution
- Average financial metrics

#### Analytics Views
- **Fraud Analysis**: Identify suspicious patterns and high-risk categories
- **Spending Trends**: Visualize spending patterns over time by category
- **Financial Stress Analysis**: Monitor stress levels and their correlation with financial metrics
- **User Profiles**: Individual user financial summaries

#### Filters and Controls
- Filter by User ID, Category, and Date Range
- Real-time data refresh capabilities
- Auto-refresh monitoring

### Data Schema
The application expects CSV data with the following fields:
- `date` - Transaction date
- `user_id` - Unique user identifier
- `monthly_income` - User's monthly income
- `monthly_expense_total` - Total monthly expenses
- `savings_rate` - Savings rate percentage
- `credit_score` - Credit score
- `debt_to_income_ratio` - Debt to income ratio
- `fraud_flag` - Boolean fraud indicator
- `financial_stress_level` - Stress level (Low/Medium/High)
- `category` - Expense category
- And other financial metrics...

## Troubleshooting

### Common Issues

**1. MongoDB Connection Failed**
- Ensure MongoDB service is running
- Check if port 27017 is available
- Verify MongoDB installation

**2. Import Errors**
- Check CSV file format and column names
- Ensure file path is correct
- Verify data types match expected schema

**3. Visualization Errors**
- Ensure matplotlib and seaborn are properly installed
- Check if data exists in database
- Verify filter settings

**4. GUI Issues**
- Ensure tkinter is available (usually included with Python)
- Check screen resolution compatibility
- Verify all dependencies are installed

### Performance Optimization

**For Large Datasets:**
- Increase `BATCH_SIZE` in config.py for faster imports
- Create additional MongoDB indexes for frequently queried fields
- Use date range filters to limit data processing

**Memory Management:**
- Close unused visualizations
- Use pagination for large result sets
- Monitor system resources during heavy operations

## Configuration

### Database Settings (config.py)
```python
MONGODB_URI = 'mongodb://localhost:27017/'  # MongoDB connection string
DATABASE_NAME = 'personal_finance_db'       # Database name
COLLECTION_NAME = 'financial_records'       # Collection name
```

### Application Settings
```python
WINDOW_WIDTH = 1400          # GUI window width
WINDOW_HEIGHT = 900          # GUI window height
BATCH_SIZE = 1000           # Import batch size
FRAUD_THRESHOLD = 0.5       # Fraud detection threshold
```

## Advanced Features

### Real-time Monitoring
- Enable auto-refresh for continuous data monitoring
- Set up alerts for fraud detection
- Monitor financial stress levels in real-time

### Custom Analytics
- Extend `database_manager.py` for custom queries
- Add new visualization types in `data_visualizer.py`
- Create custom filters and aggregations

### Data Export
- Export analysis results to CSV/Excel
- Generate PDF reports
- Schedule automated reports

## Security Considerations

1. **Database Security**: Use authentication for production MongoDB instances
2. **Data Privacy**: Implement data encryption for sensitive financial information
3. **Access Control**: Add user authentication and role-based access
4. **Audit Logging**: Track data access and modifications

## Support and Development

### Extending the Application
- Add new chart types in `data_visualizer.py`
- Implement additional analytics in `database_manager.py`
- Enhance GUI with new controls in `main_gui.py`

### Contributing
- Follow Python PEP 8 style guidelines
- Add comprehensive error handling
- Include unit tests for new features
- Update documentation for changes

For technical support or feature requests, refer to the project documentation or contact the development team.