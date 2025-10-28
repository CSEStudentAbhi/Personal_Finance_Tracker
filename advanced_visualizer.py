"""
Advanced Visualization Module for Machine Learning and Statistical Analysis
Creates sophisticated charts for advanced analytics results
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg as FigureCanvasTkinter
from matplotlib.figure import Figure
import tkinter as tk
from typing import List, Dict, Any, Tuple
from sklearn.metrics import confusion_matrix
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

class AdvancedVisualizer:
    def __init__(self):
        """Initialize advanced visualizer with enhanced styling"""
        # Set advanced matplotlib style
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("Set2")
        
        # Enhanced color schemes
        self.colors = {
            'primary': '#2E3440',
            'secondary': '#3B4252',
            'accent': '#5E81AC',
            'success': '#A3BE8C',
            'warning': '#EBCB8B',
            'danger': '#BF616A',
            'info': '#88C0D0',
            'light': '#ECEFF4',
            'dark': '#2E3440'
        }
        
        # ML-specific colors
        self.ml_colors = {
            'anomaly': '#BF616A',
            'normal': '#A3BE8C',
            'high_risk': '#D08770',
            'medium_risk': '#EBCB8B',
            'low_risk': '#A3BE8C',
            'cluster_0': '#5E81AC',
            'cluster_1': '#BF616A',
            'cluster_2': '#A3BE8C',
            'cluster_3': '#EBCB8B',
            'cluster_4': '#D08770'
        }
    
    def create_fraud_detection_dashboard(self, parent_frame: tk.Frame, fraud_results: Dict[str, Any]) -> FigureCanvasTkinter:
        """Create comprehensive fraud detection visualization dashboard"""
        if 'error' in fraud_results:
            return self.create_error_chart(parent_frame, fraud_results['error'])
        
        fig = Figure(figsize=(16, 12), facecolor='white')
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 1. Anomaly Detection Overview
        ax1 = fig.add_subplot(gs[0, 0])
        anomaly_data = [
            fraud_results.get('total_records', 0) - fraud_results.get('anomalies_detected', 0),
            fraud_results.get('anomalies_detected', 0)
        ]
        labels = ['Normal', 'Anomalies']
        colors = [self.ml_colors['normal'], self.ml_colors['anomaly']]
        
        wedges, texts, autotexts = ax1.pie(anomaly_data, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax1.set_title('Anomaly Detection Results', fontsize=12, fontweight='bold')
        
        # 2. Risk Distribution
        ax2 = fig.add_subplot(gs[0, 1])
        risk_levels = ['Low Risk', 'Medium Risk', 'High Risk']
        risk_counts = [
            fraud_results.get('total_records', 0) - fraud_results.get('high_risk_users', 0),
            fraud_results.get('high_risk_users', 0) // 2,  # Approximate medium risk
            fraud_results.get('high_risk_users', 0)
        ]
        risk_colors = [self.ml_colors['low_risk'], self.ml_colors['medium_risk'], self.ml_colors['high_risk']]
        
        bars = ax2.bar(risk_levels, risk_counts, color=risk_colors, alpha=0.8)
        ax2.set_title('Risk Level Distribution', fontsize=12, fontweight='bold')
        ax2.set_ylabel('Number of Users')
        
        # Add value labels on bars
        for bar, value in zip(bars, risk_counts):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{int(value)}', ha='center', va='bottom', fontsize=10)
        
        # 3. Feature Importance (if available)
        if fraud_results.get('feature_importance'):
            ax3 = fig.add_subplot(gs[0, 2])
            feature_df = pd.DataFrame(fraud_results['feature_importance'])
            top_features = feature_df.head(8)  # Top 8 features
            
            bars = ax3.barh(top_features['feature'], top_features['importance'], color=self.colors['accent'], alpha=0.7)
            ax3.set_title('Top Fraud Indicators', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Feature Importance')
            
            # Add value labels
            for bar, value in zip(bars, top_features['importance']):
                width = bar.get_width()
                ax3.text(width + width*0.01, bar.get_y() + bar.get_height()/2.,
                        f'{value:.3f}', ha='left', va='center', fontsize=9)
        
        # 4. Fraud Patterns by Category (if available)
        if fraud_results.get('fraud_patterns', {}).get('by_category'):
            ax4 = fig.add_subplot(gs[1, :2])
            category_data = fraud_results['fraud_patterns']['by_category']
            categories = list(category_data.keys())
            counts = list(category_data.values())
            
            bars = ax4.bar(categories, counts, color=self.colors['warning'], alpha=0.7)
            ax4.set_title('Fraud Incidents by Category', fontsize=12, fontweight='bold')
            ax4.set_xlabel('Category')
            ax4.set_ylabel('Fraud Count')
            ax4.tick_params(axis='x', rotation=45)
            
            # Add value labels
            for bar, value in zip(bars, counts):
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                        f'{int(value)}', ha='center', va='bottom', fontsize=9)
        
        # 5. Model Performance Metrics (if available)
        if fraud_results.get('model_performance'):
            ax5 = fig.add_subplot(gs[1, 2])
            performance = fraud_results['model_performance']
            
            metrics = ['Precision', 'Recall', 'F1-Score']
            values = [
                performance.get('1', {}).get('precision', 0),
                performance.get('1', {}).get('recall', 0),
                performance.get('1', {}).get('f1-score', 0)
            ]
            
            bars = ax5.bar(metrics, values, color=[self.colors['success'], self.colors['info'], self.colors['accent']], alpha=0.8)
            ax5.set_title('Model Performance', fontsize=12, fontweight='bold')
            ax5.set_ylabel('Score')
            ax5.set_ylim(0, 1)
            
            # Add value labels
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax5.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{value:.3f}', ha='center', va='bottom', fontsize=10)
        
        # 6. Anomaly Score Distribution
        if fraud_results.get('detailed_results'):
            ax6 = fig.add_subplot(gs[2, :])
            detailed_df = pd.DataFrame(fraud_results['detailed_results'])
            
            # Create histogram of anomaly probabilities
            normal_scores = detailed_df[detailed_df['is_anomaly'] == False]['anomaly_probability']
            anomaly_scores = detailed_df[detailed_df['is_anomaly'] == True]['anomaly_probability']
            
            ax6.hist(normal_scores, bins=30, alpha=0.7, label='Normal', color=self.ml_colors['normal'], density=True)
            ax6.hist(anomaly_scores, bins=30, alpha=0.7, label='Anomalies', color=self.ml_colors['anomaly'], density=True)
            
            ax6.set_title('Anomaly Score Distribution', fontsize=12, fontweight='bold')
            ax6.set_xlabel('Anomaly Probability Score')
            ax6.set_ylabel('Density')
            ax6.legend()
            ax6.axvline(x=0, color='red', linestyle='--', alpha=0.7, label='Decision Boundary')
        
        fig.suptitle('Advanced Fraud Detection Analytics Dashboard', fontsize=16, fontweight='bold')
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_customer_segmentation_chart(self, parent_frame: tk.Frame, segmentation_results: Dict[str, Any]) -> FigureCanvasTkinter:
        """Create customer segmentation visualization"""
        if 'error' in segmentation_results:
            return self.create_error_chart(parent_frame, segmentation_results['error'])
        
        fig = Figure(figsize=(16, 10), facecolor='white')
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        # 1. PCA Scatter Plot with Clusters
        if segmentation_results.get('pca_coordinates'):
            ax1 = fig.add_subplot(gs[0, :2])
            pca_data = segmentation_results['pca_coordinates']
            
            # Create scatter plot for each cluster
            unique_clusters = list(set(pca_data['cluster']))
            for i, cluster in enumerate(unique_clusters):
                cluster_mask = [c == cluster for c in pca_data['cluster']]
                cluster_x = [x for x, mask in zip(pca_data['pca_x'], cluster_mask) if mask]
                cluster_y = [y for y, mask in zip(pca_data['pca_y'], cluster_mask) if mask]
                
                color = list(self.ml_colors.values())[i % len(self.ml_colors)]
                ax1.scatter(cluster_x, cluster_y, c=color, label=f'Cluster {cluster}', alpha=0.7, s=50)
            
            ax1.set_title('Customer Segmentation (PCA Visualization)', fontsize=12, fontweight='bold')
            ax1.set_xlabel(f'PC1 ({segmentation_results.get("pca_variance_explained", [0, 0])[0]:.1%} variance)')
            ax1.set_ylabel(f'PC2 ({segmentation_results.get("pca_variance_explained", [0, 0])[1]:.1%} variance)')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
        
        # 2. Cluster Size Distribution
        ax2 = fig.add_subplot(gs[0, 2])
        if segmentation_results.get('cluster_analysis'):
            cluster_sizes = []
            cluster_labels = []
            
            for cluster_id, cluster_info in segmentation_results['cluster_analysis'].items():
                cluster_sizes.append(cluster_info['size'])
                cluster_labels.append(f"Cluster {cluster_id.split('_')[1]}")
            
            colors = [list(self.ml_colors.values())[i % len(self.ml_colors)] for i in range(len(cluster_sizes))]
            wedges, texts, autotexts = ax2.pie(cluster_sizes, labels=cluster_labels, colors=colors, 
                                              autopct='%1.1f%%', startangle=90)
            ax2.set_title('Cluster Size Distribution', fontsize=12, fontweight='bold')
        
        # 3. Cluster Characteristics Comparison
        if segmentation_results.get('cluster_analysis'):
            ax3 = fig.add_subplot(gs[1, :])
            
            # Prepare data for comparison
            clusters = []
            avg_incomes = []
            avg_expenses = []
            avg_savings = []
            avg_credit = []
            
            for cluster_id, cluster_info in segmentation_results['cluster_analysis'].items():
                clusters.append(f"Cluster {cluster_id.split('_')[1]}")
                avg_incomes.append(cluster_info.get('avg_income', 0))
                avg_expenses.append(cluster_info.get('avg_expenses', 0))
                avg_savings.append(cluster_info.get('avg_savings_rate', 0) * 100)  # Convert to percentage
                avg_credit.append(cluster_info.get('avg_credit_score', 0) / 10)  # Scale for visualization
            
            x = np.arange(len(clusters))
            width = 0.2
            
            bars1 = ax3.bar(x - 1.5*width, [i/1000 for i in avg_incomes], width, label='Avg Income (K$)', 
                           color=self.colors['primary'], alpha=0.8)
            bars2 = ax3.bar(x - 0.5*width, [e/1000 for e in avg_expenses], width, label='Avg Expenses (K$)', 
                           color=self.colors['secondary'], alpha=0.8)
            bars3 = ax3.bar(x + 0.5*width, avg_savings, width, label='Savings Rate (%)', 
                           color=self.colors['success'], alpha=0.8)
            bars4 = ax3.bar(x + 1.5*width, [c/10 for c in avg_credit], width, label='Credit Score (/10)', 
                           color=self.colors['accent'], alpha=0.8)
            
            ax3.set_title('Cluster Characteristics Comparison', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Customer Segments')
            ax3.set_ylabel('Normalized Values')
            ax3.set_xticks(x)
            ax3.set_xticklabels(clusters)
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            
            # Add value labels on bars
            for bars in [bars1, bars2, bars3, bars4]:
                for bar in bars:
                    height = bar.get_height()
                    ax3.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                            f'{height:.1f}', ha='center', va='bottom', fontsize=8)
        
        fig.suptitle('Advanced Customer Segmentation Analysis', fontsize=16, fontweight='bold')
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_predictive_modeling_chart(self, parent_frame: tk.Frame, prediction_results: Dict[str, Any]) -> FigureCanvasTkinter:
        """Create predictive modeling visualization"""
        if 'error' in prediction_results:
            return self.create_error_chart(parent_frame, prediction_results['error'])
        
        fig = Figure(figsize=(16, 10), facecolor='white')
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        # 1. Model Performance Comparison
        ax1 = fig.add_subplot(gs[0, 0])
        if prediction_results.get('model_results'):
            models = list(prediction_results['model_results'].keys())
            r2_scores = [prediction_results['model_results'][model]['r2_score'] for model in models]
            rmse_scores = [prediction_results['model_results'][model]['rmse'] for model in models]
            
            x = np.arange(len(models))
            width = 0.35
            
            bars1 = ax1.bar(x - width/2, r2_scores, width, label='R² Score', color=self.colors['success'], alpha=0.8)
            ax1_twin = ax1.twinx()
            bars2 = ax1_twin.bar(x + width/2, rmse_scores, width, label='RMSE', color=self.colors['danger'], alpha=0.8)
            
            ax1.set_title('Model Performance Comparison', fontsize=12, fontweight='bold')
            ax1.set_xlabel('Models')
            ax1.set_ylabel('R² Score', color=self.colors['success'])
            ax1_twin.set_ylabel('RMSE', color=self.colors['danger'])
            ax1.set_xticks(x)
            ax1.set_xticklabels(models, rotation=45)
            
            # Add value labels
            for bar, value in zip(bars1, r2_scores):
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{value:.3f}', ha='center', va='bottom', fontsize=9)
        
        # 2. Feature Importance (Random Forest)
        if prediction_results.get('model_results', {}).get('Random Forest', {}).get('feature_importance'):
            ax2 = fig.add_subplot(gs[0, 1:])
            feature_df = pd.DataFrame(prediction_results['model_results']['Random Forest']['feature_importance'])
            top_features = feature_df.head(10)  # Top 10 features
            
            bars = ax2.barh(top_features['feature'], top_features['importance'], 
                           color=self.colors['accent'], alpha=0.7)
            ax2.set_title('Feature Importance (Random Forest)', fontsize=12, fontweight='bold')
            ax2.set_xlabel('Importance Score')
            
            # Add value labels
            for bar, value in zip(bars, top_features['importance']):
                width = bar.get_width()
                ax2.text(width + width*0.01, bar.get_y() + bar.get_height()/2.,
                        f'{value:.3f}', ha='left', va='center', fontsize=9)
        
        # 3. Actual vs Predicted Values
        if prediction_results.get('future_predictions'):
            ax3 = fig.add_subplot(gs[1, :2])
            pred_data = prediction_results['future_predictions']
            
            actual_values = pred_data['current_value']
            predicted_values = pred_data['predicted_value']
            
            # Scatter plot
            ax3.scatter(actual_values, predicted_values, alpha=0.6, color=self.colors['primary'])
            
            # Perfect prediction line
            min_val = min(min(actual_values), min(predicted_values))
            max_val = max(max(actual_values), max(predicted_values))
            ax3.plot([min_val, max_val], [min_val, max_val], 'r--', alpha=0.8, label='Perfect Prediction')
            
            ax3.set_title(f'Actual vs Predicted {prediction_results.get("target_variable", "Values")}', 
                         fontsize=12, fontweight='bold')
            ax3.set_xlabel('Actual Values')
            ax3.set_ylabel('Predicted Values')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            
            # Add R² annotation
            if prediction_results.get('model_results', {}).get('Random Forest'):
                r2 = prediction_results['model_results']['Random Forest']['r2_score']
                ax3.text(0.05, 0.95, f'R² = {r2:.3f}', transform=ax3.transAxes, 
                        bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
        
        # 4. Prediction Distribution
        if prediction_results.get('future_predictions'):
            ax4 = fig.add_subplot(gs[1, 2])
            predicted_values = prediction_results['future_predictions']['predicted_value']
            
            ax4.hist(predicted_values, bins=20, color=self.colors['info'], alpha=0.7, edgecolor='black')
            ax4.axvline(np.mean(predicted_values), color='red', linestyle='--', 
                       label=f'Mean: {np.mean(predicted_values):.3f}')
            ax4.set_title('Prediction Distribution', fontsize=12, fontweight='bold')
            ax4.set_xlabel('Predicted Values')
            ax4.set_ylabel('Frequency')
            ax4.legend()
            ax4.grid(True, alpha=0.3)
        
        fig.suptitle(f'Predictive Modeling: {prediction_results.get("target_variable", "Target Variable")}', 
                    fontsize=16, fontweight='bold')
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_correlation_heatmap(self, parent_frame: tk.Frame, correlation_results: Dict[str, Any]) -> FigureCanvasTkinter:
        """Create advanced correlation analysis heatmap"""
        if 'error' in correlation_results:
            return self.create_error_chart(parent_frame, correlation_results['error'])
        
        fig = Figure(figsize=(14, 10), facecolor='white')
        gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)
        
        # 1. Pearson Correlation Heatmap
        if correlation_results.get('correlation_matrix', {}).get('pearson'):
            ax1 = fig.add_subplot(gs[0, 0])
            pearson_df = pd.DataFrame(correlation_results['correlation_matrix']['pearson'])
            
            mask = np.triu(np.ones_like(pearson_df.corr(), dtype=bool))  # Mask upper triangle
            sns.heatmap(pearson_df, mask=mask, annot=True, cmap='RdBu_r', center=0,
                       square=True, fmt='.2f', cbar_kws={"shrink": .8}, ax=ax1)
            ax1.set_title('Pearson Correlation Matrix', fontsize=12, fontweight='bold')
        
        # 2. Spearman Correlation Heatmap
        if correlation_results.get('correlation_matrix', {}).get('spearman'):
            ax2 = fig.add_subplot(gs[0, 1])
            spearman_df = pd.DataFrame(correlation_results['correlation_matrix']['spearman'])
            
            mask = np.triu(np.ones_like(spearman_df.corr(), dtype=bool))
            sns.heatmap(spearman_df, mask=mask, annot=True, cmap='RdBu_r', center=0,
                       square=True, fmt='.2f', cbar_kws={"shrink": .8}, ax=ax2)
            ax2.set_title('Spearman Correlation Matrix', fontsize=12, fontweight='bold')
        
        # 3. Strong Correlations Bar Chart
        if correlation_results.get('strong_correlations'):
            ax3 = fig.add_subplot(gs[1, :])
            strong_corr = correlation_results['strong_correlations']
            
            # Prepare data
            correlation_pairs = []
            correlation_values = []
            correlation_strengths = []
            
            for corr in strong_corr[:15]:  # Top 15 correlations
                pair = f"{corr['variable1']} - {corr['variable2']}"
                correlation_pairs.append(pair)
                correlation_values.append(abs(corr['pearson_correlation']))
                correlation_strengths.append(corr['strength'])
            
            # Color by strength
            colors = [self.colors['danger'] if strength == 'Strong' else self.colors['warning'] 
                     for strength in correlation_strengths]
            
            bars = ax3.barh(correlation_pairs, correlation_values, color=colors, alpha=0.8)
            ax3.set_title('Strongest Variable Correlations', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Absolute Correlation Coefficient')
            
            # Add value labels
            for bar, value in zip(bars, correlation_values):
                width = bar.get_width()
                ax3.text(width + 0.01, bar.get_y() + bar.get_height()/2.,
                        f'{value:.3f}', ha='left', va='center', fontsize=9)
            
            # Add legend
            from matplotlib.patches import Patch
            legend_elements = [Patch(facecolor=self.colors['danger'], label='Strong (>0.7)'),
                             Patch(facecolor=self.colors['warning'], label='Moderate (0.5-0.7)')]
            ax3.legend(handles=legend_elements, loc='lower right')
        
        fig.suptitle('Advanced Correlation Analysis', fontsize=16, fontweight='bold')
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_time_series_analysis_chart(self, parent_frame: tk.Frame, time_series_results: Dict[str, Any]) -> FigureCanvasTkinter:
        """Create time series analysis visualization"""
        if 'error' in time_series_results:
            return self.create_error_chart(parent_frame, time_series_results['error'])
        
        fig = Figure(figsize=(16, 12), facecolor='white')
        gs = fig.add_gridspec(3, 2, hspace=0.4, wspace=0.3)
        
        # Prepare monthly data
        if time_series_results.get('monthly_data'):
            monthly_df = pd.DataFrame(time_series_results['monthly_data'])
            monthly_df['date'] = pd.to_datetime(monthly_df['date'])
        
        # 1. Income and Expenses Trend
        ax1 = fig.add_subplot(gs[0, :])
        if 'monthly_data' in time_series_results:
            ax1.plot(monthly_df['date'], monthly_df['monthly_income'], 
                    marker='o', label='Income', color=self.colors['success'], linewidth=2)
            ax1.plot(monthly_df['date'], monthly_df['monthly_expense_total'], 
                    marker='s', label='Expenses', color=self.colors['danger'], linewidth=2)
            
            ax1.set_title('Income vs Expenses Trend Over Time', fontsize=12, fontweight='bold')
            ax1.set_xlabel('Date')
            ax1.set_ylabel('Amount ($)')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            ax1.tick_params(axis='x', rotation=45)
        
        # 2. Savings Rate Trend
        ax2 = fig.add_subplot(gs[1, 0])
        if 'monthly_data' in time_series_results:
            ax2.plot(monthly_df['date'], monthly_df['savings_rate'] * 100, 
                    marker='o', color=self.colors['accent'], linewidth=2)
            ax2.fill_between(monthly_df['date'], monthly_df['savings_rate'] * 100, 
                           alpha=0.3, color=self.colors['accent'])
            
            ax2.set_title('Savings Rate Trend', fontsize=12, fontweight='bold')
            ax2.set_xlabel('Date')
            ax2.set_ylabel('Savings Rate (%)')
            ax2.grid(True, alpha=0.3)
            ax2.tick_params(axis='x', rotation=45)
        
        # 3. Credit Score Evolution
        ax3 = fig.add_subplot(gs[1, 1])
        if 'monthly_data' in time_series_results:
            ax3.plot(monthly_df['date'], monthly_df['credit_score'], 
                    marker='o', color=self.colors['primary'], linewidth=2)
            
            # Add trend line
            if time_series_results.get('trends', {}).get('credit_score'):
                trend_info = time_series_results['trends']['credit_score']
                x_numeric = np.arange(len(monthly_df))
                trend_line = trend_info['slope'] * x_numeric + monthly_df['credit_score'].iloc[0]
                ax3.plot(monthly_df['date'], trend_line, '--', 
                        color='red', alpha=0.7, label=f"Trend ({trend_info['trend_direction']})")
            
            ax3.set_title('Credit Score Evolution', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Date')
            ax3.set_ylabel('Credit Score')
            ax3.legend()
            ax3.grid(True, alpha=0.3)
            ax3.tick_params(axis='x', rotation=45)
        
        # 4. Trend Analysis Summary
        ax4 = fig.add_subplot(gs[2, 0])
        if time_series_results.get('trends'):
            trends = time_series_results['trends']
            variables = list(trends.keys())
            trend_strengths = []
            trend_directions = []
            
            for var in variables:
                r_squared = trends[var].get('r_squared', 0)
                trend_strengths.append(r_squared)
                trend_directions.append(1 if trends[var].get('slope', 0) > 0 else -1)
            
            # Create bar chart with colors based on direction
            colors = [self.colors['success'] if direction > 0 else self.colors['danger'] 
                     for direction in trend_directions]
            
            bars = ax4.bar(variables, trend_strengths, color=colors, alpha=0.8)
            ax4.set_title('Trend Strength (R²)', fontsize=12, fontweight='bold')
            ax4.set_ylabel('R² Score')
            ax4.tick_params(axis='x', rotation=45)
            ax4.grid(True, alpha=0.3)
            
            # Add value labels
            for bar, value in zip(bars, trend_strengths):
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{value:.3f}', ha='center', va='bottom', fontsize=9)
        
        # 5. Volatility Analysis
        ax5 = fig.add_subplot(gs[2, 1])
        if time_series_results.get('volatility'):
            volatility = time_series_results['volatility']
            variables = list(volatility.keys())
            cv_values = [volatility[var]['coefficient_of_variation'] for var in variables]
            
            bars = ax5.bar(variables, cv_values, color=self.colors['warning'], alpha=0.8)
            ax5.set_title('Volatility Analysis (CV)', fontsize=12, fontweight='bold')
            ax5.set_ylabel('Coefficient of Variation')
            ax5.tick_params(axis='x', rotation=45)
            ax5.grid(True, alpha=0.3)
            
            # Add value labels
            for bar, value in zip(bars, cv_values):
                height = bar.get_height()
                ax5.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                        f'{value:.3f}', ha='center', va='bottom', fontsize=9)
        
        fig.suptitle('Advanced Time Series Analysis', fontsize=16, fontweight='bold')
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_risk_assessment_chart(self, parent_frame: tk.Frame, risk_results: Dict[str, Any]) -> FigureCanvasTkinter:
        """Create comprehensive risk assessment visualization"""
        if 'error' in risk_results:
            return self.create_error_chart(parent_frame, risk_results['error'])
        
        fig = Figure(figsize=(16, 10), facecolor='white')
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        # 1. Risk Level Distribution
        ax1 = fig.add_subplot(gs[0, 0])
        if risk_results.get('risk_distribution'):
            risk_levels = list(risk_results['risk_distribution'].keys())
            risk_counts = list(risk_results['risk_distribution'].values())
            colors = [self.ml_colors['low_risk'], self.ml_colors['medium_risk'], self.ml_colors['high_risk']]
            
            wedges, texts, autotexts = ax1.pie(risk_counts, labels=risk_levels, colors=colors[:len(risk_levels)], 
                                              autopct='%1.1f%%', startangle=90)
            ax1.set_title('Risk Level Distribution', fontsize=12, fontweight='bold')
        
        # 2. Risk Score Distribution
        ax2 = fig.add_subplot(gs[0, 1])
        if risk_results.get('all_risk_scores'):
            risk_scores = [user['risk_score'] for user in risk_results['all_risk_scores']]
            
            ax2.hist(risk_scores, bins=20, color=self.colors['warning'], alpha=0.7, edgecolor='black')
            ax2.axvline(risk_results.get('average_risk_score', 0), color='red', linestyle='--', 
                       label=f'Average: {risk_results.get("average_risk_score", 0):.1f}')
            ax2.set_title('Risk Score Distribution', fontsize=12, fontweight='bold')
            ax2.set_xlabel('Risk Score')
            ax2.set_ylabel('Number of Users')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
        
        # 3. High-Risk Users Analysis
        ax3 = fig.add_subplot(gs[0, 2])
        if risk_results.get('high_risk_user_details'):
            high_risk_users = risk_results['high_risk_user_details']
            
            # Count risk factors
            all_factors = []
            for user in high_risk_users:
                all_factors.extend(user.get('risk_factors', []))
            
            factor_counts = pd.Series(all_factors).value_counts()
            
            bars = ax3.barh(factor_counts.index, factor_counts.values, 
                           color=self.colors['danger'], alpha=0.8)
            ax3.set_title('Common Risk Factors', fontsize=12, fontweight='bold')
            ax3.set_xlabel('Frequency')
            
            # Add value labels
            for bar, value in zip(bars, factor_counts.values):
                width = bar.get_width()
                ax3.text(width + width*0.01, bar.get_y() + bar.get_height()/2.,
                        f'{int(value)}', ha='left', va='center', fontsize=9)
        
        # 4. Risk Score vs Financial Metrics (if detailed data available)
        ax4 = fig.add_subplot(gs[1, :2])
        if risk_results.get('all_risk_scores'):
            # This would require additional data correlation
            # For now, create a sample visualization
            risk_scores = [user['risk_score'] for user in risk_results['all_risk_scores']]
            user_ids = [user['user_id'] for user in risk_results['all_risk_scores']]
            
            # Create scatter plot (sample data)
            colors = [self.ml_colors['high_risk'] if score >= 70 else 
                     self.ml_colors['medium_risk'] if score >= 40 else 
                     self.ml_colors['low_risk'] for score in risk_scores]
            
            ax4.scatter(user_ids, risk_scores, c=colors, alpha=0.7, s=50)
            ax4.set_title('Risk Scores by User', fontsize=12, fontweight='bold')
            ax4.set_xlabel('User ID')
            ax4.set_ylabel('Risk Score')
            ax4.grid(True, alpha=0.3)
            
            # Add risk level lines
            ax4.axhline(y=70, color='red', linestyle='--', alpha=0.7, label='High Risk Threshold')
            ax4.axhline(y=40, color='orange', linestyle='--', alpha=0.7, label='Medium Risk Threshold')
            ax4.legend()
        
        # 5. Risk Summary Statistics
        ax5 = fig.add_subplot(gs[1, 2])
        if risk_results.get('total_users_assessed'):
            stats_labels = ['Total Users', 'High Risk', 'Medium Risk', 'Low Risk']
            stats_values = [
                risk_results.get('total_users_assessed', 0),
                risk_results.get('risk_distribution', {}).get('High', 0),
                risk_results.get('risk_distribution', {}).get('Medium', 0),
                risk_results.get('risk_distribution', {}).get('Low', 0)
            ]
            
            bars = ax5.bar(stats_labels, stats_values, 
                          color=[self.colors['primary'], self.ml_colors['high_risk'], 
                                self.ml_colors['medium_risk'], self.ml_colors['low_risk']], alpha=0.8)
            ax5.set_title('Risk Assessment Summary', fontsize=12, fontweight='bold')
            ax5.set_ylabel('Number of Users')
            ax5.tick_params(axis='x', rotation=45)
            
            # Add value labels
            for bar, value in zip(bars, stats_values):
                height = bar.get_height()
                ax5.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                        f'{int(value)}', ha='center', va='bottom', fontsize=10)
        
        fig.suptitle('Comprehensive Risk Assessment Dashboard', fontsize=16, fontweight='bold')
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_error_chart(self, parent_frame: tk.Frame, error_message: str) -> FigureCanvasTkinter:
        """Create an error message chart"""
        fig = Figure(figsize=(8, 4), facecolor='white')
        ax = fig.add_subplot(1, 1, 1)
        ax.text(0.5, 0.5, f"Error: {error_message}", ha='center', va='center', fontsize=14, 
                color=self.colors['danger'], transform=ax.transAxes,
                bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=self.colors['danger']))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas