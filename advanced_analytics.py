"""
Advanced Analytics Module for Personal Finance Analytics
Implements machine learning, predictive modeling, and statistical analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

# Machine Learning imports
from sklearn.ensemble import IsolationForest, RandomForestClassifier, RandomForestRegressor
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, mean_squared_error, r2_score
from sklearn.decomposition import PCA
from sklearn.linear_model import LinearRegression, LogisticRegression

# Statistical analysis
from scipy import stats
from scipy.stats import pearsonr, spearmanr, chi2_contingency
import seaborn as sns
import matplotlib.pyplot as plt

class AdvancedAnalytics:
    def __init__(self, db_manager):
        """Initialize advanced analytics with database connection"""
        self.db_manager = db_manager
        self.scaler = StandardScaler()
        self.models = {}
        self.analysis_cache = {}
        
    def get_comprehensive_dataset(self, start_date: datetime = None, end_date: datetime = None) -> pd.DataFrame:
        """Get comprehensive dataset for advanced analytics"""
        try:
            # Build query filter
            match_filter = {}
            if start_date and end_date:
                match_filter["date"] = {"$gte": start_date, "$lte": end_date}
            
            # Get all data with additional computed fields
            pipeline = [
                {"$match": match_filter},
                {"$addFields": {
                    "expense_ratio": {"$divide": ["$monthly_expense_total", "$monthly_income"]},
                    "savings_amount": {"$subtract": ["$monthly_income", "$monthly_expense_total"]},
                    "debt_burden": {"$multiply": ["$debt_to_income_ratio", "$monthly_income"]},
                    "investment_ratio": {"$divide": ["$investment_amount", "$monthly_income"]},
                    "emergency_fund_ratio": {"$divide": ["$emergency_fund", "$monthly_income"]},
                    "discretionary_ratio": {"$divide": ["$discretionary_spending", "$monthly_expense_total"]},
                    "essential_ratio": {"$divide": ["$essential_spending", "$monthly_expense_total"]}
                }}
            ]
            
            cursor = self.db_manager.collection.aggregate(pipeline)
            df = pd.DataFrame(list(cursor))
            
            if df.empty:
                return df
            
            # Convert date column
            df['date'] = pd.to_datetime(df['date'])
            
            # Add time-based features
            df['year'] = df['date'].dt.year
            df['month'] = df['date'].dt.month
            df['quarter'] = df['date'].dt.quarter
            df['day_of_year'] = df['date'].dt.dayofyear
            df['month_year'] = df['date'].dt.to_period('M').astype(str)
            
            # Add lag features for time series analysis
            df = df.sort_values(['user_id', 'date'])
            for col in ['monthly_income', 'monthly_expense_total', 'savings_rate', 'credit_score']:
                df[f'{col}_lag1'] = df.groupby('user_id')[col].shift(1)
                df[f'{col}_lag3'] = df.groupby('user_id')[col].shift(3)
            
            # Add rolling averages
            for col in ['monthly_income', 'monthly_expense_total', 'credit_score']:
                df[f'{col}_rolling_3m'] = df.groupby('user_id')[col].rolling(window=3, min_periods=1).mean().reset_index(0, drop=True)
                df[f'{col}_rolling_6m'] = df.groupby('user_id')[col].rolling(window=6, min_periods=1).mean().reset_index(0, drop=True)
            
            return df
            
        except Exception as e:
            print(f"Error getting comprehensive dataset: {e}")
            return pd.DataFrame()
    
    def fraud_detection_ml(self, df: pd.DataFrame = None) -> Dict[str, Any]:
        """Advanced fraud detection using machine learning"""
        if df is None:
            df = self.get_comprehensive_dataset()
        
        if df.empty:
            return {"error": "No data available for fraud detection"}
        
        try:
            # Prepare features for fraud detection
            feature_columns = [
                'monthly_income', 'monthly_expense_total', 'savings_rate', 'credit_score',
                'debt_to_income_ratio', 'loan_payment', 'investment_amount', 'transaction_count',
                'discretionary_spending', 'essential_spending', 'expense_ratio', 'savings_amount'
            ]
            
            # Handle missing values
            features_df = df[feature_columns].fillna(df[feature_columns].median())
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features_df)
            
            # Isolation Forest for anomaly detection
            isolation_forest = IsolationForest(contamination=0.1, random_state=42)
            anomaly_scores = isolation_forest.fit_predict(features_scaled)
            anomaly_scores_prob = isolation_forest.decision_function(features_scaled)
            
            # Add results to dataframe
            df_results = df.copy()
            df_results['anomaly_score'] = anomaly_scores
            df_results['anomaly_probability'] = anomaly_scores_prob
            df_results['is_anomaly'] = anomaly_scores == -1
            
            # Supervised learning if we have fraud labels
            if 'fraud_flag' in df.columns and df['fraud_flag'].sum() > 10:
                # Random Forest for fraud classification
                rf_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
                
                X_train, X_test, y_train, y_test = train_test_split(
                    features_scaled, df['fraud_flag'], test_size=0.3, random_state=42, stratify=df['fraud_flag']
                )
                
                rf_classifier.fit(X_train, y_train)
                fraud_predictions = rf_classifier.predict_proba(features_scaled)[:, 1]
                
                df_results['fraud_probability'] = fraud_predictions
                
                # Feature importance
                feature_importance = pd.DataFrame({
                    'feature': feature_columns,
                    'importance': rf_classifier.feature_importances_
                }).sort_values('importance', ascending=False)
                
                # Model performance on test set
                y_pred = rf_classifier.predict(X_test)
                classification_rep = classification_report(y_test, y_pred, output_dict=True)
                
                self.models['fraud_classifier'] = rf_classifier
            else:
                feature_importance = None
                classification_rep = None
            
            # Analyze fraud patterns
            fraud_patterns = self.analyze_fraud_patterns(df_results)
            
            # High-risk users
            high_risk_users = df_results[
                (df_results['is_anomaly']) | 
                (df_results.get('fraud_probability', 0) > 0.7)
            ]['user_id'].unique()
            
            return {
                'total_records': len(df_results),
                'anomalies_detected': (df_results['is_anomaly']).sum(),
                'anomaly_rate': (df_results['is_anomaly']).mean() * 100,
                'high_risk_users': len(high_risk_users),
                'high_risk_user_ids': high_risk_users.tolist(),
                'feature_importance': feature_importance.to_dict('records') if feature_importance is not None else None,
                'model_performance': classification_rep,
                'fraud_patterns': fraud_patterns,
                'detailed_results': df_results[['user_id', 'date', 'is_anomaly', 'anomaly_probability'] + 
                                              (['fraud_probability'] if 'fraud_probability' in df_results.columns else [])].to_dict('records')
            }
            
        except Exception as e:
            return {"error": f"Fraud detection failed: {str(e)}"}
    
    def analyze_fraud_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze patterns in fraudulent transactions"""
        try:
            fraud_data = df[df['is_anomaly'] == True]
            
            if fraud_data.empty:
                return {"message": "No fraud patterns detected"}
            
            # Convert pd.cut results to string keys for JSON serialization
            income_ranges = pd.cut(fraud_data['monthly_income'], bins=5).value_counts()
            income_range_dict = {str(k): v for k, v in income_ranges.items()}
            
            credit_ranges = pd.cut(fraud_data['credit_score'], bins=[0, 600, 700, 800, 850]).value_counts()
            credit_range_dict = {str(k): v for k, v in credit_ranges.items()}
            
            patterns = {
                'by_category': fraud_data['category'].value_counts().to_dict(),
                'by_income_range': income_range_dict,
                'by_expense_ratio': fraud_data['expense_ratio'].describe().to_dict(),
                'by_credit_score': credit_range_dict,
                'temporal_patterns': fraud_data.groupby('month')['user_id'].count().to_dict(),
                'avg_transaction_count': float(fraud_data['transaction_count'].mean()),
                'avg_amount_involved': float(fraud_data['monthly_expense_total'].mean())
            }
            
            return patterns
            
        except Exception as e:
            return {"error": f"Pattern analysis failed: {str(e)}"}
    
    def financial_stress_prediction(self, df: pd.DataFrame = None) -> Dict[str, Any]:
        """Predict financial stress levels using machine learning"""
        if df is None:
            df = self.get_comprehensive_dataset()
        
        if df.empty:
            return {"error": "No data available for stress prediction"}
        
        try:
            # Prepare features
            feature_columns = [
                'monthly_income', 'monthly_expense_total', 'savings_rate', 'credit_score',
                'debt_to_income_ratio', 'loan_payment', 'emergency_fund', 'expense_ratio',
                'investment_ratio', 'emergency_fund_ratio'
            ]
            
            # Handle missing values and encode target
            features_df = df[feature_columns].fillna(df[feature_columns].median())
            
            if 'financial_stress_level' not in df.columns:
                return {"error": "Financial stress level data not available"}
            
            # Encode stress levels
            le = LabelEncoder()
            stress_encoded = le.fit_transform(df['financial_stress_level'])
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features_df)
            
            # Train Random Forest classifier
            rf_stress = RandomForestClassifier(n_estimators=100, random_state=42)
            
            X_train, X_test, y_train, y_test = train_test_split(
                features_scaled, stress_encoded, test_size=0.3, random_state=42, stratify=stress_encoded
            )
            
            rf_stress.fit(X_train, y_train)
            
            # Predictions
            stress_predictions = rf_stress.predict(features_scaled)
            stress_probabilities = rf_stress.predict_proba(features_scaled)
            
            # Feature importance
            feature_importance = pd.DataFrame({
                'feature': feature_columns,
                'importance': rf_stress.feature_importances_
            }).sort_values('importance', ascending=False)
            
            # Model performance
            y_pred = rf_stress.predict(X_test)
            classification_rep = classification_report(y_test, y_pred, output_dict=True)
            
            # Stress level distribution
            stress_distribution = pd.Series(le.inverse_transform(stress_predictions)).value_counts().to_dict()
            
            # High stress risk factors
            high_stress_mask = stress_predictions == le.transform(['High'])[0]
            high_stress_analysis = self.analyze_high_stress_factors(df[high_stress_mask], features_df[high_stress_mask])
            
            self.models['stress_predictor'] = rf_stress
            self.models['stress_encoder'] = le
            
            return {
                'model_accuracy': classification_rep['accuracy'],
                'stress_distribution': stress_distribution,
                'feature_importance': feature_importance.to_dict('records'),
                'high_stress_factors': high_stress_analysis,
                'predictions': {
                    'user_id': df['user_id'].tolist(),
                    'predicted_stress': le.inverse_transform(stress_predictions).tolist(),
                    'stress_probabilities': stress_probabilities.tolist()
                }
            }
            
        except Exception as e:
            return {"error": f"Stress prediction failed: {str(e)}"}
    
    def analyze_high_stress_factors(self, high_stress_df: pd.DataFrame, features_df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze factors contributing to high financial stress"""
        try:
            if high_stress_df.empty:
                return {"message": "No high stress cases found"}
            
            # Convert pd.cut results to string keys for JSON serialization
            income_dist = pd.cut(high_stress_df['monthly_income'], bins=5).value_counts()
            income_dist_dict = {str(k): v for k, v in income_dist.items()}
            
            factors = {
                'avg_debt_ratio': float(high_stress_df['debt_to_income_ratio'].mean()),
                'avg_expense_ratio': float(high_stress_df['expense_ratio'].mean()),
                'avg_credit_score': float(high_stress_df['credit_score'].mean()),
                'avg_emergency_fund_ratio': float(high_stress_df['emergency_fund_ratio'].mean()),
                'common_categories': high_stress_df['category'].value_counts().head().to_dict(),
                'income_distribution': income_dist_dict
            }
            
            return factors
            
        except Exception as e:
            return {"error": f"High stress analysis failed: {str(e)}"}
    
    def customer_segmentation(self, df: pd.DataFrame = None) -> Dict[str, Any]:
        """Advanced customer segmentation using clustering"""
        if df is None:
            df = self.get_comprehensive_dataset()
        
        if df.empty:
            return {"error": "No data available for segmentation"}
        
        try:
            # Aggregate user-level features
            user_features = df.groupby('user_id').agg({
                'monthly_income': 'mean',
                'monthly_expense_total': 'mean',
                'savings_rate': 'mean',
                'credit_score': 'mean',
                'debt_to_income_ratio': 'mean',
                'investment_amount': 'mean',
                'emergency_fund': 'mean',
                'transaction_count': 'mean',
                'expense_ratio': 'mean',
                'fraud_flag': 'sum'  # Total fraud incidents
            }).reset_index()
            
            # Scale features for clustering
            feature_columns = user_features.columns[1:]  # Exclude user_id
            features_scaled = self.scaler.fit_transform(user_features[feature_columns])
            
            # K-Means clustering
            optimal_k = self.find_optimal_clusters(features_scaled)
            kmeans = KMeans(n_clusters=optimal_k, random_state=42)
            clusters = kmeans.fit_predict(features_scaled)
            
            user_features['cluster'] = clusters
            
            # Analyze clusters
            cluster_analysis = {}
            for cluster_id in range(optimal_k):
                cluster_data = user_features[user_features['cluster'] == cluster_id]
                cluster_analysis[f'cluster_{cluster_id}'] = {
                    'size': len(cluster_data),
                    'avg_income': cluster_data['monthly_income'].mean(),
                    'avg_expenses': cluster_data['monthly_expense_total'].mean(),
                    'avg_savings_rate': cluster_data['savings_rate'].mean(),
                    'avg_credit_score': cluster_data['credit_score'].mean(),
                    'fraud_incidents': cluster_data['fraud_flag'].sum(),
                    'characteristics': self.describe_cluster(cluster_data, feature_columns)
                }
            
            # DBSCAN for outlier detection
            dbscan = DBSCAN(eps=0.5, min_samples=5)
            outlier_labels = dbscan.fit_predict(features_scaled)
            outliers = user_features[outlier_labels == -1]['user_id'].tolist()
            
            # PCA for dimensionality reduction and visualization
            pca = PCA(n_components=2)
            pca_features = pca.fit_transform(features_scaled)
            
            return {
                'optimal_clusters': optimal_k,
                'cluster_analysis': cluster_analysis,
                'outlier_users': outliers,
                'pca_variance_explained': pca.explained_variance_ratio_.tolist(),
                'user_segments': user_features[['user_id', 'cluster']].to_dict('records'),
                'pca_coordinates': {
                    'user_id': user_features['user_id'].tolist(),
                    'pca_x': pca_features[:, 0].tolist(),
                    'pca_y': pca_features[:, 1].tolist(),
                    'cluster': clusters.tolist()
                }
            }
            
        except Exception as e:
            return {"error": f"Customer segmentation failed: {str(e)}"}
    
    def find_optimal_clusters(self, features: np.ndarray, max_k: int = 10) -> int:
        """Find optimal number of clusters using elbow method"""
        try:
            inertias = []
            k_range = range(2, min(max_k + 1, len(features) // 2))
            
            for k in k_range:
                kmeans = KMeans(n_clusters=k, random_state=42)
                kmeans.fit(features)
                inertias.append(kmeans.inertia_)
            
            # Find elbow point
            if len(inertias) < 2:
                return 3  # Default
            
            # Simple elbow detection
            diffs = np.diff(inertias)
            diff2 = np.diff(diffs)
            elbow_idx = np.argmax(diff2) + 2  # +2 because of double diff and 0-indexing
            
            return k_range[min(elbow_idx, len(k_range) - 1)]
            
        except Exception:
            return 3  # Default fallback
    
    def describe_cluster(self, cluster_data: pd.DataFrame, feature_columns: List[str]) -> str:
        """Generate descriptive characteristics for a cluster"""
        try:
            characteristics = []
            
            # Income level
            avg_income = cluster_data['monthly_income'].mean()
            if avg_income > 6000:
                characteristics.append("High Income")
            elif avg_income > 4000:
                characteristics.append("Medium Income")
            else:
                characteristics.append("Low Income")
            
            # Savings behavior
            avg_savings = cluster_data['savings_rate'].mean()
            if avg_savings > 0.3:
                characteristics.append("High Savers")
            elif avg_savings > 0.1:
                characteristics.append("Moderate Savers")
            else:
                characteristics.append("Low Savers")
            
            # Credit score
            avg_credit = cluster_data['credit_score'].mean()
            if avg_credit > 750:
                characteristics.append("Excellent Credit")
            elif avg_credit > 650:
                characteristics.append("Good Credit")
            else:
                characteristics.append("Poor Credit")
            
            # Risk level
            fraud_rate = cluster_data['fraud_flag'].sum() / len(cluster_data)
            if fraud_rate > 0.1:
                characteristics.append("High Risk")
            elif fraud_rate > 0.05:
                characteristics.append("Medium Risk")
            else:
                characteristics.append("Low Risk")
            
            return ", ".join(characteristics)
            
        except Exception:
            return "Unknown Characteristics"
    
    def predictive_modeling(self, df: pd.DataFrame = None, target: str = 'savings_rate') -> Dict[str, Any]:
        """Build predictive models for financial metrics"""
        if df is None:
            df = self.get_comprehensive_dataset()
        
        if df.empty or target not in df.columns:
            return {"error": f"No data available for predicting {target}"}
        
        try:
            # Prepare features
            feature_columns = [
                'monthly_income', 'monthly_expense_total', 'credit_score',
                'debt_to_income_ratio', 'loan_payment', 'investment_amount',
                'emergency_fund', 'transaction_count', 'expense_ratio'
            ]
            
            # Remove target from features if present
            feature_columns = [col for col in feature_columns if col != target and col in df.columns]
            
            # Handle missing values
            features_df = df[feature_columns].fillna(df[feature_columns].median())
            target_series = df[target].fillna(df[target].median())
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features_df)
            
            # Train-test split
            X_train, X_test, y_train, y_test = train_test_split(
                features_scaled, target_series, test_size=0.3, random_state=42
            )
            
            # Multiple models
            models = {
                'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
                'Linear Regression': LinearRegression()
            }
            
            results = {}
            
            for model_name, model in models.items():
                # Train model
                model.fit(X_train, y_train)
                
                # Predictions
                y_pred = model.predict(X_test)
                
                # Metrics
                mse = mean_squared_error(y_test, y_pred)
                r2 = r2_score(y_test, y_pred)
                
                # Feature importance (if available)
                if hasattr(model, 'feature_importances_'):
                    feature_importance = pd.DataFrame({
                        'feature': feature_columns,
                        'importance': model.feature_importances_
                    }).sort_values('importance', ascending=False)
                else:
                    feature_importance = None
                
                results[model_name] = {
                    'mse': mse,
                    'rmse': np.sqrt(mse),
                    'r2_score': r2,
                    'feature_importance': feature_importance.to_dict('records') if feature_importance is not None else None
                }
                
                # Save best model
                if model_name == 'Random Forest':
                    self.models[f'{target}_predictor'] = model
            
            # Future predictions for all users
            future_predictions = self.models[f'{target}_predictor'].predict(features_scaled)
            
            return {
                'target_variable': target,
                'model_results': results,
                'future_predictions': {
                    'user_id': df['user_id'].tolist(),
                    'current_value': target_series.tolist(),
                    'predicted_value': future_predictions.tolist()
                }
            }
            
        except Exception as e:
            return {"error": f"Predictive modeling failed: {str(e)}"}
    
    def correlation_analysis(self, df: pd.DataFrame = None) -> Dict[str, Any]:
        """Advanced correlation analysis between financial variables"""
        if df is None:
            df = self.get_comprehensive_dataset()
        
        if df.empty:
            return {"error": "No data available for correlation analysis"}
        
        try:
            # Select numeric columns for correlation
            numeric_columns = [
                'monthly_income', 'monthly_expense_total', 'savings_rate', 'credit_score',
                'debt_to_income_ratio', 'loan_payment', 'investment_amount', 'emergency_fund',
                'transaction_count', 'discretionary_spending', 'essential_spending',
                'expense_ratio', 'savings_amount', 'investment_ratio', 'emergency_fund_ratio'
            ]
            
            # Filter existing columns
            available_columns = [col for col in numeric_columns if col in df.columns]
            correlation_df = df[available_columns].fillna(df[available_columns].median())
            
            # Pearson correlation
            pearson_corr = correlation_df.corr()
            
            # Spearman correlation (rank-based)
            spearman_corr = correlation_df.corr(method='spearman')
            
            # Find strong correlations
            strong_correlations = []
            for i in range(len(pearson_corr.columns)):
                for j in range(i+1, len(pearson_corr.columns)):
                    corr_value = pearson_corr.iloc[i, j]
                    if abs(corr_value) > 0.5:  # Strong correlation threshold
                        strong_correlations.append({
                            'variable1': pearson_corr.columns[i],
                            'variable2': pearson_corr.columns[j],
                            'pearson_correlation': corr_value,
                            'spearman_correlation': spearman_corr.iloc[i, j],
                            'strength': 'Strong' if abs(corr_value) > 0.7 else 'Moderate'
                        })
            
            # Statistical significance testing
            significant_correlations = []
            for corr in strong_correlations:
                var1_data = correlation_df[corr['variable1']]
                var2_data = correlation_df[corr['variable2']]
                
                # Pearson correlation test
                pearson_stat, pearson_p = pearsonr(var1_data, var2_data)
                
                if pearson_p < 0.05:  # Significant at 5% level
                    significant_correlations.append({
                        **corr,
                        'p_value': pearson_p,
                        'significant': True
                    })
            
            return {
                'correlation_matrix': {
                    'pearson': pearson_corr.to_dict(),
                    'spearman': spearman_corr.to_dict()
                },
                'strong_correlations': strong_correlations,
                'significant_correlations': significant_correlations,
                'summary': {
                    'total_variables': len(available_columns),
                    'strong_correlations_count': len(strong_correlations),
                    'significant_correlations_count': len(significant_correlations)
                }
            }
            
        except Exception as e:
            return {"error": f"Correlation analysis failed: {str(e)}"}
    
    def time_series_analysis(self, df: pd.DataFrame = None, user_id: int = None) -> Dict[str, Any]:
        """Time series analysis for financial trends"""
        if df is None:
            df = self.get_comprehensive_dataset()
        
        if df.empty:
            return {"error": "No data available for time series analysis"}
        
        try:
            # Filter by user if specified
            if user_id:
                df = df[df['user_id'] == user_id]
                if df.empty:
                    return {"error": f"No data found for user {user_id}"}
            
            # Sort by date
            df = df.sort_values('date')
            
            # Aggregate by month for time series
            monthly_data = df.groupby('month_year').agg({
                'monthly_income': 'mean',
                'monthly_expense_total': 'mean',
                'savings_rate': 'mean',
                'credit_score': 'mean',
                'fraud_flag': 'sum'
            }).reset_index()
            
            # Convert month_year back to datetime for analysis
            monthly_data['date'] = pd.to_datetime(monthly_data['month_year'])
            monthly_data = monthly_data.sort_values('date')
            
            # Trend analysis
            trends = {}
            for column in ['monthly_income', 'monthly_expense_total', 'savings_rate', 'credit_score']:
                if column in monthly_data.columns:
                    # Linear trend
                    x = np.arange(len(monthly_data))
                    y = monthly_data[column].values
                    
                    # Remove NaN values
                    mask = ~np.isnan(y)
                    if mask.sum() > 1:
                        slope, intercept, r_value, p_value, std_err = stats.linregress(x[mask], y[mask])
                        
                        trends[column] = {
                            'slope': slope,
                            'r_squared': r_value**2,
                            'p_value': p_value,
                            'trend_direction': 'Increasing' if slope > 0 else 'Decreasing',
                            'trend_strength': 'Strong' if abs(r_value) > 0.7 else 'Moderate' if abs(r_value) > 0.3 else 'Weak'
                        }
            
            # Seasonality analysis
            if len(monthly_data) >= 12:
                seasonality = self.analyze_seasonality(monthly_data)
            else:
                seasonality = {"message": "Insufficient data for seasonality analysis"}
            
            # Volatility analysis
            volatility = {}
            for column in ['monthly_income', 'monthly_expense_total', 'savings_rate']:
                if column in monthly_data.columns:
                    volatility[column] = {
                        'standard_deviation': monthly_data[column].std(),
                        'coefficient_of_variation': monthly_data[column].std() / monthly_data[column].mean() if monthly_data[column].mean() != 0 else 0
                    }
            
            return {
                'time_period': {
                    'start_date': monthly_data['date'].min().strftime('%Y-%m-%d'),
                    'end_date': monthly_data['date'].max().strftime('%Y-%m-%d'),
                    'total_months': len(monthly_data)
                },
                'trends': trends,
                'seasonality': seasonality,
                'volatility': volatility,
                'monthly_data': monthly_data.to_dict('records')
            }
            
        except Exception as e:
            return {"error": f"Time series analysis failed: {str(e)}"}
    
    def analyze_seasonality(self, monthly_data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze seasonal patterns in financial data"""
        try:
            monthly_data['month'] = monthly_data['date'].dt.month
            
            seasonality_results = {}
            
            for column in ['monthly_income', 'monthly_expense_total', 'savings_rate']:
                if column in monthly_data.columns:
                    # Group by month and calculate average
                    seasonal_pattern = monthly_data.groupby('month')[column].mean()
                    
                    # Calculate seasonal strength (coefficient of variation)
                    seasonal_strength = seasonal_pattern.std() / seasonal_pattern.mean() if seasonal_pattern.mean() != 0 else 0
                    
                    seasonality_results[column] = {
                        'seasonal_pattern': seasonal_pattern.to_dict(),
                        'seasonal_strength': seasonal_strength,
                        'peak_month': seasonal_pattern.idxmax(),
                        'trough_month': seasonal_pattern.idxmin()
                    }
            
            return seasonality_results
            
        except Exception as e:
            return {"error": f"Seasonality analysis failed: {str(e)}"}
    
    def risk_assessment(self, df: pd.DataFrame = None) -> Dict[str, Any]:
        """Comprehensive financial risk assessment"""
        if df is None:
            df = self.get_comprehensive_dataset()
        
        if df.empty:
            return {"error": "No data available for risk assessment"}
        
        try:
            # Calculate risk metrics for each user
            user_risk = df.groupby('user_id').agg({
                'debt_to_income_ratio': 'mean',
                'credit_score': 'mean',
                'savings_rate': 'mean',
                'emergency_fund_ratio': 'mean',
                'expense_ratio': 'mean',
                'fraud_flag': 'sum',
                'monthly_income': ['mean', 'std'],
                'monthly_expense_total': ['mean', 'std']
            }).reset_index()
            
            # Flatten column names
            user_risk.columns = ['user_id', 'avg_debt_ratio', 'avg_credit_score', 'avg_savings_rate',
                               'avg_emergency_fund_ratio', 'avg_expense_ratio', 'fraud_incidents',
                               'avg_income', 'income_volatility', 'avg_expenses', 'expense_volatility']
            
            # Calculate risk scores
            risk_scores = []
            
            for _, user in user_risk.iterrows():
                risk_score = 0
                risk_factors = []
                
                # Debt risk
                if user['avg_debt_ratio'] > 0.4:
                    risk_score += 25
                    risk_factors.append("High Debt Ratio")
                elif user['avg_debt_ratio'] > 0.3:
                    risk_score += 15
                    risk_factors.append("Moderate Debt Ratio")
                
                # Credit risk
                if user['avg_credit_score'] < 600:
                    risk_score += 30
                    risk_factors.append("Poor Credit Score")
                elif user['avg_credit_score'] < 700:
                    risk_score += 15
                    risk_factors.append("Fair Credit Score")
                
                # Savings risk
                if user['avg_savings_rate'] < 0.05:
                    risk_score += 20
                    risk_factors.append("Low Savings Rate")
                elif user['avg_savings_rate'] < 0.1:
                    risk_score += 10
                    risk_factors.append("Moderate Savings Rate")
                
                # Emergency fund risk
                if user['avg_emergency_fund_ratio'] < 0.1:
                    risk_score += 15
                    risk_factors.append("Insufficient Emergency Fund")
                
                # Expense risk
                if user['avg_expense_ratio'] > 0.9:
                    risk_score += 20
                    risk_factors.append("High Expense Ratio")
                
                # Fraud risk
                if user['fraud_incidents'] > 0:
                    risk_score += user['fraud_incidents'] * 10
                    risk_factors.append("Fraud History")
                
                # Income volatility risk
                cv_income = user['income_volatility'] / user['avg_income'] if user['avg_income'] > 0 else 0
                if cv_income > 0.3:
                    risk_score += 15
                    risk_factors.append("High Income Volatility")
                
                # Risk level classification
                if risk_score >= 70:
                    risk_level = "High"
                elif risk_score >= 40:
                    risk_level = "Medium"
                else:
                    risk_level = "Low"
                
                risk_scores.append({
                    'user_id': user['user_id'],
                    'risk_score': min(risk_score, 100),  # Cap at 100
                    'risk_level': risk_level,
                    'risk_factors': risk_factors
                })
            
            # Overall risk distribution
            risk_df = pd.DataFrame(risk_scores)
            risk_distribution = risk_df['risk_level'].value_counts().to_dict()
            
            # High-risk users analysis
            high_risk_users = risk_df[risk_df['risk_level'] == 'High']
            
            return {
                'total_users_assessed': len(risk_scores),
                'risk_distribution': risk_distribution,
                'average_risk_score': risk_df['risk_score'].mean(),
                'high_risk_users': len(high_risk_users),
                'high_risk_user_details': high_risk_users.to_dict('records'),
                'all_risk_scores': risk_scores
            }
            
        except Exception as e:
            return {"error": f"Risk assessment failed: {str(e)}"}
    
    def generate_insights_report(self, df: pd.DataFrame = None) -> Dict[str, Any]:
        """Generate comprehensive insights report"""
        if df is None:
            df = self.get_comprehensive_dataset()
        
        if df.empty:
            return {"error": "No data available for insights generation"}
        
        try:
            insights = {
                'data_summary': {
                    'total_records': len(df),
                    'unique_users': df['user_id'].nunique(),
                    'date_range': {
                        'start': df['date'].min().strftime('%Y-%m-%d'),
                        'end': df['date'].max().strftime('%Y-%m-%d')
                    },
                    'categories': df['category'].nunique()
                },
                'key_findings': [],
                'recommendations': [],
                'alerts': []
            }
            
            # Financial health insights
            avg_savings_rate = df['savings_rate'].mean()
            if avg_savings_rate < 0.1:
                insights['key_findings'].append("Low average savings rate across users")
                insights['recommendations'].append("Implement savings education programs")
            
            # Fraud insights
            fraud_rate = df['fraud_flag'].mean()
            if fraud_rate > 0.05:
                insights['alerts'].append(f"High fraud rate detected: {fraud_rate:.2%}")
                insights['recommendations'].append("Enhance fraud detection systems")
            
            # Credit score insights
            low_credit_users = (df['credit_score'] < 650).sum()
            if low_credit_users > len(df) * 0.3:
                insights['key_findings'].append("High percentage of users with poor credit scores")
                insights['recommendations'].append("Offer credit improvement programs")
            
            # Debt insights
            high_debt_users = (df['debt_to_income_ratio'] > 0.4).sum()
            if high_debt_users > 0:
                insights['alerts'].append(f"{high_debt_users} users with high debt-to-income ratios")
                insights['recommendations'].append("Provide debt management counseling")
            
            # Spending pattern insights
            high_spenders = (df['expense_ratio'] > 0.9).sum()
            if high_spenders > 0:
                insights['key_findings'].append(f"{high_spenders} users spending >90% of income")
                insights['recommendations'].append("Implement budgeting assistance programs")
            
            return insights
            
        except Exception as e:
            return {"error": f"Insights generation failed: {str(e)}"}
    
    def clear_cache(self):
        """Clear analysis cache"""
        self.analysis_cache.clear()
        print("Analysis cache cleared")
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about trained models"""
        model_info = {}
        for model_name, model in self.models.items():
            model_info[model_name] = {
                'type': type(model).__name__,
                'trained': True
            }
        return model_info