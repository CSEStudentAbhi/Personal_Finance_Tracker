"""
Streamlit GUI for Personal Finance Analytics Dashboard
Modern web-based interface using Streamlit
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

# Import custom modules
from database_manager import DatabaseManager
from advanced_analytics import AdvancedAnalytics
from config import Config

# Page configuration
st.set_page_config(
    page_title="Personal Finance Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #2E3440;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 0.75rem;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 0.75rem;
        border-radius: 0.25rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'db_manager' not in st.session_state:
    st.session_state.db_manager = None
if 'advanced_analytics' not in st.session_state:
    st.session_state.advanced_analytics = None
if 'connected' not in st.session_state:
    st.session_state.connected = False

def connect_to_database():
    """Connect to MongoDB database"""
    try:
        with st.spinner("Connecting to MongoDB..."):
            st.session_state.db_manager = DatabaseManager()
            st.session_state.advanced_analytics = AdvancedAnalytics(st.session_state.db_manager)
            st.session_state.connected = True
        st.success("✅ Successfully connected to MongoDB!")
        return True
    except Exception as e:
        st.error(f"❌ Database connection failed: {str(e)}")
        return False

def import_sample_data():
    """Import sample data for demonstration"""
    if not st.session_state.connected:
        st.error("Please connect to database first")
        return
    
    try:
        with st.spinner("Generating and importing sample data..."):
            from demo_advanced_analytics import create_sample_data
            sample_df = create_sample_data()
            stats = st.session_state.db_manager.import_csv_data_from_dataframe(sample_df)
        st.success(f"✅ Successfully imported {stats['inserted_records']} records!")
        return stats
    except Exception as e:
        st.error(f"❌ Data import failed: {str(e)}")
        return None

def import_uploaded_csv(uploaded_file):
    """Import uploaded CSV file to MongoDB"""
    if not st.session_state.connected:
        st.error("Please connect to database first")
        return
    
    try:
        with st.spinner("Processing and importing CSV file..."):
            # Read the uploaded CSV file
            df = pd.read_csv(uploaded_file)
            
            # Display preview of the data
            st.subheader("📋 Data Preview")
            st.dataframe(df.head(), use_container_width=True)
            
            # Show basic info about the dataset
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Rows", len(df))
            with col2:
                st.metric("Total Columns", len(df.columns))
            with col3:
                st.metric("File Size", f"{uploaded_file.size / 1024:.1f} KB")
            
            # Import to database
            stats = st.session_state.db_manager.import_csv_data_from_dataframe(df)
            
        st.success(f"✅ Successfully imported {stats['inserted_records']} records from {uploaded_file.name}!")
        
        # Show column information
        with st.expander("📊 Dataset Information"):
            st.write("**Columns in your dataset:**")
            for i, col in enumerate(df.columns, 1):
                st.write(f"{i}. {col} ({df[col].dtype})")
        
        return stats
        
    except Exception as e:
        st.error(f"❌ CSV import failed: {str(e)}")
        return None

def create_dashboard_metrics_display(metrics):
    """Display dashboard metrics in a nice format"""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Users", f"{metrics.get('total_users', 0):,}")
    with col2:
        st.metric("Total Records", f"{metrics.get('total_records', 0):,}")
    with col3:
        st.metric("Fraud Rate", f"{metrics.get('fraud_rate', 0):.2f}%")
    with col4:
        st.metric("Avg Credit Score", f"{metrics.get('avg_credit_score', 0):.0f}")

def create_simple_charts(metrics):
    """Create simple charts for dashboard"""
    col1, col2 = st.columns(2)
    
    with col1:
        # Financial Health Pie Chart
        high_stress = max(0, metrics.get('high_stress_users', 0))
        low_credit = max(0, metrics.get('low_credit_users', 0))
        total_users = max(1, metrics.get('total_users', 1))
        healthy = max(0, total_users - high_stress - low_credit)
        
        fig_pie = px.pie(
            values=[high_stress, low_credit, healthy],
            names=['High Stress', 'Low Credit', 'Healthy'],
            title="Financial Health Distribution",
            color_discrete_map={'High Stress': '#BF616A', 'Low Credit': '#EBCB8B', 'Healthy': '#A3BE8C'}
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # System Statistics Bar Chart
        stats_data = {
            'Metric': ['Total Users', 'Total Records', 'Fraud Incidents'],
            'Value': [
                metrics.get('total_users', 0),
                metrics.get('total_records', 0),
                metrics.get('fraud_incidents', 0)
            ]
        }
        
        fig_bar = px.bar(
            stats_data, x='Metric', y='Value',
            title="System Statistics",
            color='Metric',
            color_discrete_map={
                'Total Users': '#2E3440',
                'Total Records': '#5E81AC', 
                'Fraud Incidents': '#BF616A'
            }
        )
        st.plotly_chart(fig_bar, use_container_width=True)

def create_fraud_analysis_charts(fraud_data):
    """Create fraud analysis charts"""
    if not fraud_data:
        st.warning("No fraud data available")
        return
    
    # Convert to DataFrame for easier handling
    df = pd.DataFrame(fraud_data)
    if df.empty:
        st.warning("No fraud data to display")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Fraud incidents over time
        if 'month_year' in df.columns and 'fraud_count' in df.columns:
            monthly_fraud = df.groupby('month_year')['fraud_count'].sum().reset_index()
            fig = px.line(monthly_fraud, x='month_year', y='fraud_count',
                         title="Fraud Incidents Over Time",
                         markers=True)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Fraud by category
        if 'category' in df.columns and 'fraud_count' in df.columns:
            category_fraud = df.groupby('category')['fraud_count'].sum().reset_index()
            fig = px.bar(category_fraud, x='category', y='fraud_count',
                        title="Fraud by Category",
                        color='fraud_count',
                        color_continuous_scale='Reds')
            st.plotly_chart(fig, use_container_width=True)

def create_spending_trends_charts(trends_data):
    """Create spending trends visualization"""
    if not trends_data:
        st.warning("No spending trends data available")
        return
    
    df = pd.DataFrame(trends_data)
    if df.empty:
        st.warning("No spending trends data to display")
        return
    
    # Extract category and month_year from _id field
    df['category'] = df['_id'].apply(lambda x: x.get('category', 'Unknown'))
    df['month_year'] = df['_id'].apply(lambda x: x.get('month_year', 'Unknown'))
    
    # Create pivot table for heatmap
    pivot_df = df.pivot(index='category', columns='month_year', values='total_spending')
    pivot_df = pivot_df.fillna(0)
    
    # Spending trends heatmap
    fig = px.imshow(pivot_df.values,
                    x=pivot_df.columns,
                    y=pivot_df.index,
                    color_continuous_scale='YlOrRd',
                    title="Spending Trends Heatmap",
                    labels=dict(x="Month-Year", y="Category", color="Total Spending"))
    st.plotly_chart(fig, use_container_width=True)
    
    # Category totals bar chart
    category_totals = df.groupby('category')['total_spending'].sum().sort_values(ascending=False)
    fig = px.bar(x=category_totals.index, y=category_totals.values,
                title="Total Spending by Category",
                labels={'x': 'Category', 'y': 'Total Spending ($)'})
    st.plotly_chart(fig, use_container_width=True)

def create_financial_stress_charts(stress_data):
    """Create financial stress analysis charts"""
    if not stress_data:
        st.warning("No financial stress data available")
        return
    
    df = pd.DataFrame(stress_data)
    if df.empty:
        st.warning("No financial stress data to display")
        return
    
    df['stress_level'] = df['_id']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Stress level distribution
        fig = px.pie(df, values='user_count', names='stress_level',
                    title="Users by Stress Level",
                    color_discrete_map={'Low': '#A3BE8C', 'Medium': '#EBCB8B', 'High': '#BF616A'})
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Average income by stress level
        fig = px.bar(df, x='stress_level', y='avg_income',
                    title="Average Income by Stress Level",
                    color='stress_level',
                    color_discrete_map={'Low': '#A3BE8C', 'Medium': '#EBCB8B', 'High': '#BF616A'})
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        # Credit score by stress level
        fig = px.bar(df, x='stress_level', y='avg_credit_score',
                    title="Average Credit Score by Stress Level",
                    color='stress_level',
                    color_discrete_map={'Low': '#A3BE8C', 'Medium': '#EBCB8B', 'High': '#BF616A'})
        st.plotly_chart(fig, use_container_width=True)
def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">📊 Personal Finance Analytics Dashboard</h1>', 
                unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Controls")
        
        # Database Connection
        st.subheader("Database Connection")
        if st.button("🔌 Connect to MongoDB", type="primary"):
            connect_to_database()
        
        if st.session_state.connected:
            st.markdown('<div class="success-box">✅ Connected to MongoDB</div>', 
                       unsafe_allow_html=True)
            
            if st.button("📥 Import Sample Data"):
                import_sample_data()
        else:
            st.markdown('<div class="error-box">❌ Not connected to database</div>', 
                       unsafe_allow_html=True)
        
        st.divider()
        
        # File Upload Section
        st.subheader("� AData Import")
        uploaded_file = st.file_uploader(
            "Upload CSV Dataset",
            type=['csv'],
            help="Upload your personal finance CSV dataset"
        )
        
        if uploaded_file is not None and st.session_state.connected:
            if st.button("📤 Import Uploaded CSV"):
                import_uploaded_csv(uploaded_file)
        
        st.divider()
        
        # Analytics Options
        st.subheader("📊 Analytics")
        analysis_type = st.selectbox(
            "Choose Analysis Type:",
            ["Dashboard Overview", "Fraud Analysis", "Spending Trends", "Financial Stress Analysis",
             "ML Fraud Detection", "Customer Segmentation", "Predictive Modeling", 
             "Correlation Analysis", "Time Series Analysis", "Risk Assessment"]
        )
        
        # Predictive Modeling Target Selection
        if analysis_type == "Predictive Modeling":
            target_variable = st.selectbox(
                "Select Target Variable:",
                ["savings_rate", "credit_score", "monthly_income", "monthly_expense_total"]
            )
        
        run_analysis = st.button("🚀 Run Analysis", disabled=not st.session_state.connected)
    
    # Main Content Area
    if run_analysis and st.session_state.connected:
        
        if analysis_type == "Dashboard Overview":
            with st.spinner("Loading dashboard overview..."):
                try:
                    metrics = st.session_state.db_manager.get_dashboard_metrics()
                    
                    st.subheader("📈 Key Metrics")
                    create_dashboard_metrics_display(metrics)
                    
                    st.subheader("📊 Financial Health Overview")
                    create_simple_charts(metrics)
                    
                    # Additional details
                    st.subheader("💰 Financial Details")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("Average Income", f"${metrics.get('avg_income', 0):,.2f}")
                        st.metric("High Stress Users", f"{metrics.get('high_stress_users', 0)}")
                    
                    with col2:
                        st.metric("Average Expenses", f"${metrics.get('avg_expenses', 0):,.2f}")
                        st.metric("Low Credit Users", f"{metrics.get('low_credit_users', 0)}")
                        
                except Exception as e:
                    st.error(f"Error loading dashboard: {str(e)}")
        
        elif analysis_type == "Fraud Analysis":
            with st.spinner("Loading fraud analysis..."):
                try:
                    fraud_data = st.session_state.db_manager.get_fraud_analysis()
                    
                    st.subheader("🔍 Fraud Analysis")
                    
                    if fraud_data:
                        # Display fraud statistics
                        total_fraud = sum(item.get('fraud_count', 0) for item in fraud_data)
                        unique_categories = len(set(item['_id'].get('category', '') for item in fraud_data))
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Total Fraud Incidents", total_fraud)
                        with col2:
                            st.metric("Affected Categories", unique_categories)
                        
                        # Create fraud analysis charts
                        create_fraud_analysis_charts(fraud_data)
                    else:
                        st.info("No fraud incidents found in the data")
                        
                except Exception as e:
                    st.error(f"Error in fraud analysis: {str(e)}")
        
        elif analysis_type == "Spending Trends":
            with st.spinner("Loading spending trends..."):
                try:
                    # Parse date filters if available
                    start_date = None
                    end_date = None
                    
                    trends_data = st.session_state.db_manager.get_category_spending_trends(start_date, end_date)
                    
                    st.subheader("📈 Spending Trends Analysis")
                    
                    if trends_data:
                        # Display spending statistics
                        total_spending = sum(item.get('total_spending', 0) for item in trends_data)
                        unique_categories = len(set(item['_id'].get('category', '') for item in trends_data))
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Total Spending", f"${total_spending:,.2f}")
                        with col2:
                            st.metric("Categories Analyzed", unique_categories)
                        
                        # Create spending trends charts
                        create_spending_trends_charts(trends_data)
                    else:
                        st.info("No spending trends data available")
                        
                except Exception as e:
                    st.error(f"Error in spending trends analysis: {str(e)}")
        
        elif analysis_type == "Financial Stress Analysis":
            with st.spinner("Loading financial stress analysis..."):
                try:
                    stress_data = st.session_state.db_manager.get_financial_stress_analysis()
                    
                    st.subheader("😰 Financial Stress Analysis")
                    
                    if stress_data:
                        # Display stress statistics
                        total_users = sum(item.get('user_count', 0) for item in stress_data)
                        high_stress_users = next((item.get('user_count', 0) for item in stress_data if item.get('_id') == 'High'), 0)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.metric("Total Users Analyzed", total_users)
                        with col2:
                            st.metric("High Stress Users", high_stress_users)
                        
                        # Create financial stress charts
                        create_financial_stress_charts(stress_data)
                    else:
                        st.info("No financial stress data available")
                        
                except Exception as e:
                    st.error(f"Error in financial stress analysis: {str(e)}")
        
        elif analysis_type == "ML Fraud Detection":
            with st.spinner("Running ML fraud detection analysis..."):
                try:
                    fraud_results = st.session_state.advanced_analytics.fraud_detection_ml()
                    
                    st.subheader("🔍 ML Fraud Detection Results")
                    
                    # Key metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Records", f"{fraud_results.get('total_records', 0):,}")
                    with col2:
                        st.metric("Anomalies Detected", f"{fraud_results.get('anomalies_detected', 0):,}")
                    with col3:
                        st.metric("Anomaly Rate", f"{fraud_results.get('anomaly_rate', 0):.2f}%")
                    
                    # Anomaly detection pie chart
                    if fraud_results.get('anomalies_detected', 0) > 0:
                        anomaly_data = [
                            fraud_results.get('total_records', 0) - fraud_results.get('anomalies_detected', 0),
                            fraud_results.get('anomalies_detected', 0)
                        ]
                        
                        fig = px.pie(
                            values=anomaly_data,
                            names=['Normal', 'Anomalies'],
                            title="Anomaly Detection Results",
                            color_discrete_map={'Normal': '#A3BE8C', 'Anomalies': '#BF616A'}
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Feature importance
                    if fraud_results.get('feature_importance'):
                        st.subheader("🎯 Top Fraud Indicators")
                        feature_df = pd.DataFrame(fraud_results['feature_importance'])
                        st.dataframe(feature_df.head(10), use_container_width=True)
                        
                except Exception as e:
                    st.error(f"Error in fraud detection: {str(e)}")
        
        elif analysis_type == "Customer Segmentation":
            with st.spinner("Running customer segmentation analysis..."):
                try:
                    segmentation_results = st.session_state.advanced_analytics.customer_segmentation()
                    
                    st.subheader("👥 Customer Segmentation Results")
                    
                    # Key metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Optimal Clusters", f"{segmentation_results.get('optimal_clusters', 0)}")
                    with col2:
                        st.metric("Outlier Users", f"{len(segmentation_results.get('outlier_users', []))}")
                    with col3:
                        if segmentation_results.get('pca_variance_explained'):
                            variance = sum(segmentation_results['pca_variance_explained'])
                            st.metric("PCA Variance Explained", f"{variance:.1%}")
                    
                    # Cluster analysis table
                    if segmentation_results.get('cluster_analysis'):
                        st.subheader("🎯 Cluster Characteristics")
                        cluster_data = []
                        for cluster_id, cluster_info in segmentation_results['cluster_analysis'].items():
                            cluster_data.append({
                                'Cluster': cluster_id.split('_')[1],
                                'Size': cluster_info['size'],
                                'Avg Income': f"${cluster_info['avg_income']:,.2f}",
                                'Avg Credit Score': f"{cluster_info['avg_credit_score']:.0f}",
                                'Characteristics': cluster_info['characteristics']
                            })
                        
                        cluster_df = pd.DataFrame(cluster_data)
                        st.dataframe(cluster_df, use_container_width=True)
                        
                except Exception as e:
                    st.error(f"Error in customer segmentation: {str(e)}")
        
        elif analysis_type == "Predictive Modeling":
            with st.spinner(f"Running predictive modeling for {target_variable}..."):
                try:
                    prediction_results = st.session_state.advanced_analytics.predictive_modeling(target=target_variable)
                    
                    st.subheader(f"🔮 Predictive Modeling: {target_variable.replace('_', ' ').title()}")
                    
                    # Model performance
                    if prediction_results.get('model_results'):
                        st.subheader("📊 Model Performance")
                        
                        perf_data = []
                        for model_name, metrics in prediction_results['model_results'].items():
                            perf_data.append({
                                'Model': model_name,
                                'R² Score': f"{metrics['r2_score']:.3f}",
                                'RMSE': f"{metrics['rmse']:.3f}"
                            })
                        
                        perf_df = pd.DataFrame(perf_data)
                        st.dataframe(perf_df, use_container_width=True)
                        
                        # Feature importance for Random Forest
                        rf_results = prediction_results['model_results'].get('Random Forest', {})
                        if rf_results.get('feature_importance'):
                            st.subheader("🎯 Feature Importance (Random Forest)")
                            feature_df = pd.DataFrame(rf_results['feature_importance'])
                            st.dataframe(feature_df.head(10), use_container_width=True)
                    
                except Exception as e:
                    st.error(f"Error in predictive modeling: {str(e)}")
        
        elif analysis_type == "Correlation Analysis":
            with st.spinner("Running correlation analysis..."):
                try:
                    correlation_results = st.session_state.advanced_analytics.correlation_analysis()
                    
                    st.subheader("🔗 Correlation Analysis")
                    
                    # Display summary
                    if correlation_results.get('summary'):
                        summary = correlation_results['summary']
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Variables Analyzed", f"{summary.get('total_variables', 0)}")
                        with col2:
                            st.metric("Strong Correlations", f"{summary.get('strong_correlations_count', 0)}")
                        with col3:
                            st.metric("Significant Correlations", f"{summary.get('significant_correlations_count', 0)}")
                    
                    # Strong correlations table
                    if correlation_results.get('strong_correlations'):
                        st.subheader("🎯 Strongest Correlations")
                        corr_data = []
                        for corr in correlation_results['strong_correlations'][:15]:
                            corr_data.append({
                                'Variable 1': corr['variable1'],
                                'Variable 2': corr['variable2'],
                                'Pearson Correlation': f"{corr['pearson_correlation']:.3f}",
                                'Spearman Correlation': f"{corr['spearman_correlation']:.3f}",
                                'Strength': corr['strength']
                            })
                        
                        corr_df = pd.DataFrame(corr_data)
                        st.dataframe(corr_df, use_container_width=True)
                        
                        # Correlation heatmap
                        if correlation_results.get('correlation_matrix', {}).get('pearson'):
                            st.subheader("🔥 Correlation Heatmap")
                            pearson_df = pd.DataFrame(correlation_results['correlation_matrix']['pearson'])
                            
                            fig = px.imshow(pearson_df.values,
                                          x=pearson_df.columns,
                                          y=pearson_df.index,
                                          color_continuous_scale='RdBu_r',
                                          title="Pearson Correlation Matrix",
                                          zmin=-1, zmax=1)
                            st.plotly_chart(fig, use_container_width=True)
                        
                except Exception as e:
                    st.error(f"Error in correlation analysis: {str(e)}")
        
        elif analysis_type == "Time Series Analysis":
            with st.spinner("Running time series analysis..."):
                try:
                    # Option to analyze specific user
                    user_filter = st.sidebar.selectbox("Analyze Specific User:", ["All Users"] + 
                                                      [str(uid) for uid in range(1, 101)])  # Assuming user IDs 1-100
                    target_user = None if user_filter == "All Users" else int(user_filter)
                    
                    time_series_results = st.session_state.advanced_analytics.time_series_analysis(user_id=target_user)
                    
                    st.subheader(f"⏰ Time Series Analysis" + (f" - User {target_user}" if target_user else " - All Users"))
                    
                    if time_series_results.get('time_period'):
                        period = time_series_results['time_period']
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Start Date", period.get('start_date', 'N/A'))
                        with col2:
                            st.metric("End Date", period.get('end_date', 'N/A'))
                        with col3:
                            st.metric("Total Months", f"{period.get('total_months', 0)}")
                    
                    # Trends analysis
                    if time_series_results.get('trends'):
                        st.subheader("📈 Trend Analysis")
                        trends_data = []
                        for variable, trend_info in time_series_results['trends'].items():
                            trends_data.append({
                                'Variable': variable.replace('_', ' ').title(),
                                'Trend Direction': trend_info.get('trend_direction', 'Unknown'),
                                'Trend Strength': trend_info.get('trend_strength', 'Unknown'),
                                'R² Score': f"{trend_info.get('r_squared', 0):.3f}",
                                'P-Value': f"{trend_info.get('p_value', 0):.3f}"
                            })
                        
                        trends_df = pd.DataFrame(trends_data)
                        st.dataframe(trends_df, use_container_width=True)
                    
                    # Monthly data visualization
                    if time_series_results.get('monthly_data'):
                        st.subheader("📊 Monthly Trends")
                        monthly_df = pd.DataFrame(time_series_results['monthly_data'])
                        
                        if 'date' in monthly_df.columns:
                            monthly_df['date'] = pd.to_datetime(monthly_df['date'])
                            
                            # Income vs Expenses over time
                            fig = go.Figure()
                            fig.add_trace(go.Scatter(x=monthly_df['date'], y=monthly_df['monthly_income'],
                                                   mode='lines+markers', name='Income', line=dict(color='#A3BE8C')))
                            fig.add_trace(go.Scatter(x=monthly_df['date'], y=monthly_df['monthly_expense_total'],
                                                   mode='lines+markers', name='Expenses', line=dict(color='#BF616A')))
                            
                            fig.update_layout(title="Income vs Expenses Over Time",
                                            xaxis_title="Date",
                                            yaxis_title="Amount ($)")
                            st.plotly_chart(fig, use_container_width=True)
                        
                except Exception as e:
                    st.error(f"Error in time series analysis: {str(e)}")
        
        elif analysis_type == "Risk Assessment":
            with st.spinner("Running comprehensive risk assessment..."):
                try:
                    risk_results = st.session_state.advanced_analytics.risk_assessment()
                    
                    st.subheader("⚠️ Risk Assessment Results")
                    
                    # Key metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Users Assessed", f"{risk_results.get('total_users_assessed', 0)}")
                    with col2:
                        st.metric("Average Risk Score", f"{risk_results.get('average_risk_score', 0):.1f}/100")
                    with col3:
                        st.metric("High-Risk Users", f"{risk_results.get('high_risk_users', 0)}")
                    with col4:
                        if risk_results.get('risk_distribution'):
                            low_risk = risk_results['risk_distribution'].get('Low', 0)
                            st.metric("Low-Risk Users", f"{low_risk}")
                    
                    # Risk distribution chart
                    if risk_results.get('risk_distribution'):
                        st.subheader("📊 Risk Level Distribution")
                        
                        risk_df = pd.DataFrame(list(risk_results['risk_distribution'].items()), 
                                             columns=['Risk Level', 'Count'])
                        
                        fig = px.pie(risk_df, values='Count', names='Risk Level',
                                   color_discrete_map={'Low': '#A3BE8C', 'Medium': '#EBCB8B', 'High': '#BF616A'})
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # High-risk users details
                    if risk_results.get('high_risk_user_details'):
                        st.subheader("🚨 High-Risk Users")
                        high_risk_data = []
                        for user in risk_results['high_risk_user_details'][:10]:
                            high_risk_data.append({
                                'User ID': user['user_id'],
                                'Risk Score': f"{user['risk_score']}/100",
                                'Risk Level': user['risk_level'],
                                'Risk Factors': ', '.join(user['risk_factors'][:3])
                            })
                        
                        high_risk_df = pd.DataFrame(high_risk_data)
                        st.dataframe(high_risk_df, use_container_width=True)
                        
                except Exception as e:
                    st.error(f"Error in risk assessment: {str(e)}")
    
    elif not st.session_state.connected:
        # Welcome message
        st.info("👋 Welcome to Personal Finance Analytics! Please connect to MongoDB to get started.")
        
        # Feature overview
        st.subheader("🚀 Features")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **📊 Dashboard Analytics**
            - Financial health overview
            - Key performance metrics
            - System statistics
            """)
        
        with col2:
            st.markdown("""
            **🧠 Machine Learning**
            - Fraud detection
            - Customer segmentation
            - Predictive modeling
            """)
        
        with col3:
            st.markdown("""
            **📈 Advanced Analysis**
            - Risk assessment
            - Statistical analysis
            - Interactive visualizations
            """)

if __name__ == "__main__":
    main()