#!/usr/bin/env python3
"""
Demonstration Script for Advanced Analytics Capabilities
Shows how to use machine learning and statistical analysis features
"""

import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

# Import our modules
from database_manager import DatabaseManager
from advanced_analytics import AdvancedAnalytics
from config import Config

def create_sample_data():
    """Create sample financial data for demonstration"""
    print("📊 Creating sample financial data...")
    
    np.random.seed(42)  # For reproducible results
    
    # Generate sample data
    n_users = 100
    n_records_per_user = 12  # 12 months of data
    
    data = []
    
    for user_id in range(1, n_users + 1):
        # User characteristics
        base_income = np.random.uniform(3000, 8000)
        risk_profile = np.random.choice(['low', 'medium', 'high'], p=[0.6, 0.3, 0.1])
        
        for month in range(n_records_per_user):
            date = datetime(2023, 1, 1) + timedelta(days=30 * month)
            
            # Generate correlated financial data
            monthly_income = base_income + np.random.normal(0, base_income * 0.1)
            
            # Expenses based on income and risk profile
            if risk_profile == 'high':
                expense_ratio = np.random.uniform(0.8, 1.2)
                credit_score = np.random.uniform(500, 650)
                debt_ratio = np.random.uniform(0.3, 0.6)
                fraud_prob = 0.15
            elif risk_profile == 'medium':
                expense_ratio = np.random.uniform(0.6, 0.9)
                credit_score = np.random.uniform(650, 750)
                debt_ratio = np.random.uniform(0.2, 0.4)
                fraud_prob = 0.05
            else:  # low risk
                expense_ratio = np.random.uniform(0.4, 0.7)
                credit_score = np.random.uniform(750, 850)
                debt_ratio = np.random.uniform(0.1, 0.3)
                fraud_prob = 0.02
            
            monthly_expenses = monthly_income * expense_ratio
            savings_rate = max(0, (monthly_income - monthly_expenses) / monthly_income)
            
            # Add some noise and trends
            credit_score += np.random.normal(0, 20)
            credit_score = np.clip(credit_score, 300, 850)
            
            record = {
                'date': date,
                'user_id': user_id,
                'monthly_income': round(monthly_income, 2),
                'monthly_expense_total': round(monthly_expenses, 2),
                'savings_rate': round(savings_rate, 3),
                'credit_score': round(credit_score, 1),
                'debt_to_income_ratio': round(debt_ratio, 3),
                'loan_payment': round(monthly_income * debt_ratio * 0.3, 2),
                'investment_amount': round(monthly_income * savings_rate * 0.5, 2),
                'emergency_fund': round(monthly_income * np.random.uniform(0.1, 0.5), 2),
                'transaction_count': np.random.randint(20, 100),
                'fraud_flag': np.random.random() < fraud_prob,
                'discretionary_spending': round(monthly_expenses * np.random.uniform(0.2, 0.4), 2),
                'essential_spending': round(monthly_expenses * np.random.uniform(0.6, 0.8), 2),
                'category': np.random.choice(['Groceries', 'Transportation', 'Entertainment', 'Healthcare', 'Utilities']),
                'financial_stress_level': np.random.choice(['Low', 'Medium', 'High'], 
                                                         p=[0.7, 0.2, 0.1] if risk_profile == 'low' else
                                                           [0.3, 0.5, 0.2] if risk_profile == 'medium' else
                                                           [0.1, 0.3, 0.6]),
                'savings_goal_met': savings_rate > 0.2,  # Goal met if savings rate > 20%
                'budget_goal': monthly_income * 0.8,  # Budget goal is 80% of income
                'financial_scenario': np.random.choice(['normal', 'inflation', 'recession'], p=[0.6, 0.3, 0.1]),
                'subscription_services': np.random.randint(1, 10),
                'rent_or_mortgage': monthly_expenses * np.random.uniform(0.25, 0.4),
                'cash_flow_status': 'Positive' if savings_rate > 0 else 'Negative',
                'financial_advice_score': np.random.uniform(0, 100),
                'actual_savings': max(0, monthly_income - monthly_expenses),
                'income_type': np.random.choice(['Salary', 'Freelance'], p=[0.7, 0.3])
            }
            
            data.append(record)
    
    df = pd.DataFrame(data)
    print(f"✅ Created {len(df)} sample records for {n_users} users")
    return df

def demonstrate_fraud_detection(analytics):
    """Demonstrate ML-based fraud detection"""
    print("\n🔍 FRAUD DETECTION ANALYSIS")
    print("=" * 50)
    
    try:
        results = analytics.fraud_detection_ml()
        
        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return
        
        print(f"📊 Analysis Results:")
        print(f"   • Total Records: {results.get('total_records', 0):,}")
        print(f"   • Anomalies Detected: {results.get('anomalies_detected', 0):,}")
        print(f"   • Anomaly Rate: {results.get('anomaly_rate', 0):.2f}%")
        print(f"   • High-Risk Users: {results.get('high_risk_users', 0)}")
        
        if results.get('feature_importance'):
            print(f"\n🎯 Top Fraud Indicators:")
            for i, feature in enumerate(results['feature_importance'][:5], 1):
                print(f"   {i}. {feature['feature']}: {feature['importance']:.3f}")
        
        if results.get('model_performance'):
            perf = results['model_performance']
            if '1' in perf:  # Fraud class performance
                print(f"\n📈 Model Performance:")
                print(f"   • Precision: {perf['1']['precision']:.3f}")
                print(f"   • Recall: {perf['1']['recall']:.3f}")
                print(f"   • F1-Score: {perf['1']['f1-score']:.3f}")
        
    except Exception as e:
        print(f"❌ Fraud detection failed: {e}")

def demonstrate_customer_segmentation(analytics):
    """Demonstrate customer segmentation"""
    print("\n👥 CUSTOMER SEGMENTATION ANALYSIS")
    print("=" * 50)
    
    try:
        results = analytics.customer_segmentation()
        
        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return
        
        print(f"📊 Segmentation Results:")
        print(f"   • Optimal Clusters: {results.get('optimal_clusters', 0)}")
        print(f"   • Outlier Users: {len(results.get('outlier_users', []))}")
        
        if results.get('cluster_analysis'):
            print(f"\n🎯 Cluster Characteristics:")
            for cluster_id, cluster_info in results['cluster_analysis'].items():
                print(f"\n   {cluster_id.upper()}:")
                print(f"     • Size: {cluster_info['size']} users")
                print(f"     • Avg Income: ${cluster_info['avg_income']:,.2f}")
                print(f"     • Avg Credit Score: {cluster_info['avg_credit_score']:.0f}")
                print(f"     • Characteristics: {cluster_info['characteristics']}")
        
        if results.get('pca_variance_explained'):
            variance = results['pca_variance_explained']
            print(f"\n📈 PCA Analysis:")
            print(f"   • PC1 Variance Explained: {variance[0]:.1%}")
            print(f"   • PC2 Variance Explained: {variance[1]:.1%}")
            print(f"   • Total Variance Captured: {sum(variance):.1%}")
        
    except Exception as e:
        print(f"❌ Customer segmentation failed: {e}")

def demonstrate_predictive_modeling(analytics):
    """Demonstrate predictive modeling"""
    print("\n📈 PREDICTIVE MODELING ANALYSIS")
    print("=" * 50)
    
    targets = ['savings_rate', 'credit_score']
    
    for target in targets:
        print(f"\n🎯 Predicting: {target.replace('_', ' ').title()}")
        print("-" * 30)
        
        try:
            results = analytics.predictive_modeling(target=target)
            
            if 'error' in results:
                print(f"❌ Error: {results['error']}")
                continue
            
            if results.get('model_results'):
                print(f"📊 Model Performance:")
                for model_name, metrics in results['model_results'].items():
                    print(f"   {model_name}:")
                    print(f"     • R² Score: {metrics['r2_score']:.3f}")
                    print(f"     • RMSE: {metrics['rmse']:.3f}")
                
                # Show feature importance for Random Forest
                rf_results = results['model_results'].get('Random Forest', {})
                if rf_results.get('feature_importance'):
                    print(f"\n   🎯 Top Predictive Features:")
                    for i, feature in enumerate(rf_results['feature_importance'][:3], 1):
                        print(f"     {i}. {feature['feature']}: {feature['importance']:.3f}")
            
        except Exception as e:
            print(f"❌ Predictive modeling failed for {target}: {e}")

def demonstrate_correlation_analysis(analytics):
    """Demonstrate correlation analysis"""
    print("\n🔗 CORRELATION ANALYSIS")
    print("=" * 50)
    
    try:
        results = analytics.correlation_analysis()
        
        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return
        
        summary = results.get('summary', {})
        print(f"📊 Analysis Summary:")
        print(f"   • Variables Analyzed: {summary.get('total_variables', 0)}")
        print(f"   • Strong Correlations: {summary.get('strong_correlations_count', 0)}")
        print(f"   • Significant Correlations: {summary.get('significant_correlations_count', 0)}")
        
        if results.get('strong_correlations'):
            print(f"\n🎯 Strongest Correlations:")
            for i, corr in enumerate(results['strong_correlations'][:5], 1):
                print(f"   {i}. {corr['variable1']} ↔ {corr['variable2']}")
                print(f"      Correlation: {corr['pearson_correlation']:.3f} ({corr['strength']})")
        
    except Exception as e:
        print(f"❌ Correlation analysis failed: {e}")

def demonstrate_risk_assessment(analytics):
    """Demonstrate risk assessment"""
    print("\n⚠️ RISK ASSESSMENT ANALYSIS")
    print("=" * 50)
    
    try:
        results = analytics.risk_assessment()
        
        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return
        
        print(f"📊 Risk Assessment Results:")
        print(f"   • Users Assessed: {results.get('total_users_assessed', 0)}")
        print(f"   • Average Risk Score: {results.get('average_risk_score', 0):.1f}/100")
        print(f"   • High-Risk Users: {results.get('high_risk_users', 0)}")
        
        if results.get('risk_distribution'):
            print(f"\n🎯 Risk Distribution:")
            for risk_level, count in results['risk_distribution'].items():
                print(f"   • {risk_level} Risk: {count} users")
        
        if results.get('high_risk_user_details'):
            print(f"\n⚠️ Common Risk Factors:")
            all_factors = []
            for user in results['high_risk_user_details'][:10]:  # Top 10 high-risk users
                all_factors.extend(user.get('risk_factors', []))
            
            factor_counts = pd.Series(all_factors).value_counts()
            for factor, count in factor_counts.head(5).items():
                print(f"   • {factor}: {count} users")
        
    except Exception as e:
        print(f"❌ Risk assessment failed: {e}")

def demonstrate_insights_generation(analytics):
    """Demonstrate insights generation"""
    print("\n💡 INSIGHTS GENERATION")
    print("=" * 50)
    
    try:
        results = analytics.generate_insights_report()
        
        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return
        
        print(f"📊 Data Summary:")
        summary = results.get('data_summary', {})
        print(f"   • Total Records: {summary.get('total_records', 0):,}")
        print(f"   • Unique Users: {summary.get('unique_users', 0):,}")
        print(f"   • Date Range: {summary.get('date_range', {}).get('start', 'N/A')} to {summary.get('date_range', {}).get('end', 'N/A')}")
        
        if results.get('key_findings'):
            print(f"\n🎯 Key Findings:")
            for i, finding in enumerate(results['key_findings'], 1):
                print(f"   {i}. {finding}")
        
        if results.get('recommendations'):
            print(f"\n💡 Recommendations:")
            for i, recommendation in enumerate(results['recommendations'], 1):
                print(f"   {i}. {recommendation}")
        
        if results.get('alerts'):
            print(f"\n⚠️ Critical Alerts:")
            for i, alert in enumerate(results['alerts'], 1):
                print(f"   {i}. {alert}")
        
    except Exception as e:
        print(f"❌ Insights generation failed: {e}")

def main():
    """Main demonstration function"""
    print("🚀 ADVANCED ANALYTICS DEMONSTRATION")
    print("=" * 60)
    print("This demo showcases the machine learning and statistical")
    print("analysis capabilities of the Personal Finance Analytics system.")
    print("=" * 60)
    
    try:
        # Create sample data
        sample_df = create_sample_data()
        
        # Initialize database manager
        print("\n🗄️ Connecting to MongoDB...")
        db_manager = DatabaseManager()
        
        # Import sample data
        print("📥 Importing sample data to MongoDB...")
        import_stats = db_manager.import_csv_data_from_dataframe(sample_df)
        print(f"✅ Imported {import_stats.get('inserted_records', 0)} records")
        
        # Initialize advanced analytics
        print("\n🧠 Initializing Advanced Analytics...")
        analytics = AdvancedAnalytics(db_manager)
        print("✅ Advanced Analytics initialized")
        
        # Run demonstrations
        demonstrate_fraud_detection(analytics)
        demonstrate_customer_segmentation(analytics)
        demonstrate_predictive_modeling(analytics)
        demonstrate_correlation_analysis(analytics)
        demonstrate_risk_assessment(analytics)
        demonstrate_insights_generation(analytics)
        
        print("\n" + "=" * 60)
        print("🎉 DEMONSTRATION COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("\nNext Steps:")
        print("1. Launch the GUI application: python main_gui.py")
        print("2. Connect to MongoDB and explore the Advanced Analytics menu")
        print("3. Try different analysis types with your own data")
        print("4. Customize parameters in config.py for your use case")
        
        # Close database connection
        db_manager.close_connection()
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Demonstration interrupted by user")
    except Exception as e:
        print(f"\n\n💥 Demonstration failed: {e}")
        import traceback
        traceback.print_exc()

# Add method to database manager for DataFrame import
def import_csv_data_from_dataframe(self, df):
    """Import data from pandas DataFrame to MongoDB"""
    try:
        # Data preprocessing
        df = self.preprocess_data(df)
        
        # Convert DataFrame to dictionary records
        records = df.to_dict('records')
        
        # Clear existing data
        self.collection.delete_many({})
        
        # Batch insert
        batch_size = Config.BATCH_SIZE
        inserted_count = 0
        
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            result = self.collection.insert_many(batch, ordered=False)
            inserted_count += len(result.inserted_ids)
        
        stats = {
            'total_records': len(df),
            'inserted_records': inserted_count,
            'collection_size': self.collection.count_documents({}),
            'import_date': datetime.now()
        }
        
        return stats
        
    except Exception as e:
        print(f"✗ DataFrame import failed: {e}")
        raise

# Monkey patch the method to DatabaseManager
DatabaseManager.import_csv_data_from_dataframe = import_csv_data_from_dataframe

if __name__ == "__main__":
    main()