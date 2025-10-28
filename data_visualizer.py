"""
Data Visualization Module for Personal Finance Analytics
Creates charts and graphs for the GUI dashboard
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg as FigureCanvasTkinter
from matplotlib.figure import Figure
import tkinter as tk
from typing import List, Dict, Any, Tuple

class DataVisualizer:
    def __init__(self):
        """Initialize the data visualizer with styling"""
        # Set matplotlib style - handle different seaborn versions
        try:
            plt.style.use('seaborn-v0_8')
        except OSError:
            try:
                plt.style.use('seaborn')
            except OSError:
                plt.style.use('default')
        
        sns.set_palette("husl")
        
        # Color scheme
        self.colors = {
            'primary': '#2E3440',
            'secondary': '#3B4252',
            'accent': '#5E81AC',
            'success': '#A3BE8C',
            'warning': '#EBCB8B',
            'danger': '#BF616A'
        }
    
    def create_dashboard_overview_chart(self, parent_frame: tk.Frame, metrics: Dict[str, Any]) -> FigureCanvasTkinter:
        """Create overview metrics chart for dashboard"""
        fig = Figure(figsize=(12, 6), facecolor='white')
        
        # Create subplots for different metrics
        gs = fig.add_gridspec(2, 3, hspace=0.3, wspace=0.3)
        
        # 1. Financial Health Overview (Pie Chart)
        ax1 = fig.add_subplot(gs[0, 0])
        health_data = [
            metrics.get('high_stress_users', 0),
            metrics.get('low_credit_users', 0),
            metrics.get('total_users', 0) - metrics.get('high_stress_users', 0) - metrics.get('low_credit_users', 0)
        ]
        health_labels = ['High Stress', 'Low Credit', 'Healthy']
        colors = [self.colors['danger'], self.colors['warning'], self.colors['success']]
        
        ax1.pie(health_data, labels=health_labels, colors=colors, autopct='%1.1f%%', startangle=90)
        ax1.set_title('Financial Health Distribution', fontsize=10, fontweight='bold')
        
        # 2. Fraud Rate Gauge
        ax2 = fig.add_subplot(gs[0, 1])
        fraud_rate = metrics.get('fraud_rate', 0)
        ax2.bar(['Fraud Rate'], [fraud_rate], color=self.colors['danger'], alpha=0.7)
        ax2.set_ylabel('Percentage (%)')
        ax2.set_title('Fraud Detection Rate', fontsize=10, fontweight='bold')
        ax2.set_ylim(0, max(10, fraud_rate * 1.2))
        
        # 3. Average Metrics Bar Chart
        ax3 = fig.add_subplot(gs[0, 2])
        avg_metrics = ['Income', 'Expenses', 'Savings Rate', 'Credit Score']
        avg_values = [
            metrics.get('avg_income', 0) / 1000,  # Convert to thousands
            metrics.get('avg_expenses', 0) / 1000,
            metrics.get('avg_savings_rate', 0) * 100,  # Convert to percentage
            metrics.get('avg_credit_score', 0) / 10  # Scale down for visualization
        ]
        
        bars = ax3.bar(avg_metrics, avg_values, color=[self.colors['accent'], self.colors['secondary'], 
                                                      self.colors['success'], self.colors['primary']])
        ax3.set_title('Average Financial Metrics', fontsize=10, fontweight='bold')
        ax3.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar, value in zip(bars, avg_values):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{value:.1f}', ha='center', va='bottom', fontsize=8)
        
        # 4. User Statistics
        ax4 = fig.add_subplot(gs[1, :])
        stats_labels = ['Total Users', 'Total Records', 'Fraud Incidents', 'High Stress Users']
        stats_values = [
            metrics.get('total_users', 0),
            metrics.get('total_records', 0),
            metrics.get('fraud_incidents', 0),
            metrics.get('high_stress_users', 0)
        ]
        
        bars = ax4.bar(stats_labels, stats_values, color=[self.colors['primary'], self.colors['accent'], 
                                                         self.colors['danger'], self.colors['warning']])
        ax4.set_title('System Statistics', fontsize=12, fontweight='bold')
        ax4.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for bar, value in zip(bars, stats_values):
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{int(value)}', ha='center', va='bottom', fontsize=9)
        
        fig.suptitle('Personal Finance Analytics Dashboard Overview', fontsize=14, fontweight='bold')
        
        # Create canvas and return
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_spending_trends_chart(self, parent_frame: tk.Frame, trends_data: List[Dict[str, Any]]) -> FigureCanvasTkinter:
        """Create spending trends visualization"""
        if not trends_data:
            return self.create_empty_chart(parent_frame, "No spending trends data available")
        
        # Convert data to DataFrame for easier manipulation
        df = pd.DataFrame(trends_data)
        df['category'] = df['_id'].apply(lambda x: x['category'])
        df['month_year'] = df['_id'].apply(lambda x: x['month_year'])
        
        # Create pivot table for heatmap
        pivot_df = df.pivot(index='category', columns='month_year', values='total_spending')
        pivot_df = pivot_df.fillna(0)
        
        fig = Figure(figsize=(12, 8), facecolor='white')
        
        # Create spending trends heatmap
        ax1 = fig.add_subplot(2, 1, 1)
        sns.heatmap(pivot_df, annot=False, cmap='YlOrRd', ax=ax1, cbar_kws={'label': 'Total Spending ($)'})
        ax1.set_title('Spending Trends by Category Over Time', fontsize=12, fontweight='bold')
        ax1.set_xlabel('Month-Year')
        ax1.set_ylabel('Category')
        
        # Create category totals bar chart
        ax2 = fig.add_subplot(2, 1, 2)
        category_totals = df.groupby('category')['total_spending'].sum().sort_values(ascending=False)
        
        bars = ax2.bar(category_totals.index, category_totals.values, color=self.colors['accent'], alpha=0.7)
        ax2.set_title('Total Spending by Category', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Category')
        ax2.set_ylabel('Total Spending ($)')
        ax2.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for bar, value in zip(bars, category_totals.values):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'${value:,.0f}', ha='center', va='bottom', fontsize=8)
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_fraud_analysis_chart(self, parent_frame: tk.Frame, fraud_data: List[Dict[str, Any]]) -> FigureCanvasTkinter:
        """Create fraud analysis visualization"""
        if not fraud_data:
            return self.create_empty_chart(parent_frame, "No fraud data available")
        
        df = pd.DataFrame(fraud_data)
        df['month_year'] = df['_id'].apply(lambda x: x['month_year'])
        df['category'] = df['_id'].apply(lambda x: x['category'])
        df['affected_users_count'] = df['affected_users'].apply(len)
        
        fig = Figure(figsize=(12, 8), facecolor='white')
        
        # Fraud incidents over time
        ax1 = fig.add_subplot(2, 2, 1)
        monthly_fraud = df.groupby('month_year')['fraud_count'].sum().sort_index()
        ax1.plot(monthly_fraud.index, monthly_fraud.values, marker='o', color=self.colors['danger'], linewidth=2)
        ax1.set_title('Fraud Incidents Over Time', fontsize=10, fontweight='bold')
        ax1.set_xlabel('Month-Year')
        ax1.set_ylabel('Fraud Count')
        ax1.tick_params(axis='x', rotation=45)
        
        # Fraud by category
        ax2 = fig.add_subplot(2, 2, 2)
        category_fraud = df.groupby('category')['fraud_count'].sum().sort_values(ascending=False)
        bars = ax2.bar(category_fraud.index, category_fraud.values, color=self.colors['warning'], alpha=0.7)
        ax2.set_title('Fraud by Category', fontsize=10, fontweight='bold')
        ax2.set_xlabel('Category')
        ax2.set_ylabel('Fraud Count')
        ax2.tick_params(axis='x', rotation=45)
        
        # Average transaction amount in fraud cases
        ax3 = fig.add_subplot(2, 2, 3)
        avg_amounts = df.groupby('category')['avg_transaction_amount'].mean().sort_values(ascending=False)
        bars = ax3.bar(avg_amounts.index, avg_amounts.values, color=self.colors['accent'], alpha=0.7)
        ax3.set_title('Avg Transaction Amount in Fraud Cases', fontsize=10, fontweight='bold')
        ax3.set_xlabel('Category')
        ax3.set_ylabel('Amount ($)')
        ax3.tick_params(axis='x', rotation=45)
        
        # Affected users distribution
        ax4 = fig.add_subplot(2, 2, 4)
        user_distribution = df['affected_users_count'].value_counts().sort_index()
        ax4.bar(user_distribution.index, user_distribution.values, color=self.colors['secondary'], alpha=0.7)
        ax4.set_title('Distribution of Affected Users', fontsize=10, fontweight='bold')
        ax4.set_xlabel('Number of Affected Users')
        ax4.set_ylabel('Frequency')
        
        fig.suptitle('Fraud Analysis Dashboard', fontsize=14, fontweight='bold')
        fig.tight_layout()
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_financial_stress_chart(self, parent_frame: tk.Frame, stress_data: List[Dict[str, Any]]) -> FigureCanvasTkinter:
        """Create financial stress level analysis chart"""
        if not stress_data:
            return self.create_empty_chart(parent_frame, "No stress level data available")
        
        df = pd.DataFrame(stress_data)
        df['stress_level'] = df['_id']
        
        fig = Figure(figsize=(12, 6), facecolor='white')
        
        # Stress level distribution
        ax1 = fig.add_subplot(1, 3, 1)
        colors_map = {'Low': self.colors['success'], 'Medium': self.colors['warning'], 'High': self.colors['danger']}
        bar_colors = [colors_map.get(level, self.colors['primary']) for level in df['stress_level']]
        
        bars = ax1.bar(df['stress_level'], df['user_count'], color=bar_colors, alpha=0.7)
        ax1.set_title('Users by Stress Level', fontsize=10, fontweight='bold')
        ax1.set_xlabel('Stress Level')
        ax1.set_ylabel('Number of Users')
        
        # Add value labels
        for bar, value in zip(bars, df['user_count']):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                    f'{int(value)}', ha='center', va='bottom', fontsize=9)
        
        # Average income by stress level
        ax2 = fig.add_subplot(1, 3, 2)
        bars = ax2.bar(df['stress_level'], df['avg_income'], color=self.colors['accent'], alpha=0.7)
        ax2.set_title('Average Income by Stress Level', fontsize=10, fontweight='bold')
        ax2.set_xlabel('Stress Level')
        ax2.set_ylabel('Average Income ($)')
        
        # Credit score by stress level
        ax3 = fig.add_subplot(1, 3, 3)
        bars = ax3.bar(df['stress_level'], df['avg_credit_score'], color=self.colors['primary'], alpha=0.7)
        ax3.set_title('Average Credit Score by Stress Level', fontsize=10, fontweight='bold')
        ax3.set_xlabel('Stress Level')
        ax3.set_ylabel('Average Credit Score')
        
        fig.suptitle('Financial Stress Level Analysis', fontsize=14, fontweight='bold')
        fig.tight_layout()
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_user_profile_chart(self, parent_frame: tk.Frame, user_data: Dict[str, Any]) -> FigureCanvasTkinter:
        """Create individual user profile visualization"""
        if not user_data:
            return self.create_empty_chart(parent_frame, "No user data available")
        
        fig = Figure(figsize=(10, 6), facecolor='white')
        
        # User metrics radar chart would be ideal, but let's use bar charts for simplicity
        ax1 = fig.add_subplot(1, 2, 1)
        
        metrics = ['Avg Income', 'Avg Expenses', 'Avg Savings Rate', 'Avg Credit Score']
        values = [
            user_data.get('avg_income', 0) / 1000,
            user_data.get('avg_expenses', 0) / 1000,
            user_data.get('avg_savings_rate', 0) * 100,
            user_data.get('avg_credit_score', 0) / 10
        ]
        
        bars = ax1.bar(metrics, values, color=[self.colors['accent'], self.colors['secondary'], 
                                              self.colors['success'], self.colors['primary']], alpha=0.7)
        ax1.set_title(f'User {user_data.get("_id", "N/A")} Financial Profile', fontsize=12, fontweight='bold')
        ax1.tick_params(axis='x', rotation=45)
        
        # User statistics
        ax2 = fig.add_subplot(1, 2, 2)
        stats = ['Total Records', 'Fraud Incidents', 'Avg Stress Level']
        stat_values = [
            user_data.get('total_records', 0),
            user_data.get('total_fraud_incidents', 0),
            user_data.get('avg_stress_level', 0)
        ]
        
        bars = ax2.bar(stats, stat_values, color=[self.colors['primary'], self.colors['danger'], 
                                                 self.colors['warning']], alpha=0.7)
        ax2.set_title('User Activity Statistics', fontsize=12, fontweight='bold')
        ax2.tick_params(axis='x', rotation=45)
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas
    
    def create_empty_chart(self, parent_frame: tk.Frame, message: str) -> FigureCanvasTkinter:
        """Create an empty chart with a message"""
        fig = Figure(figsize=(8, 4), facecolor='white')
        ax = fig.add_subplot(1, 1, 1)
        ax.text(0.5, 0.5, message, ha='center', va='center', fontsize=14, 
                color=self.colors['secondary'], transform=ax.transAxes)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        canvas = FigureCanvasTkinter(fig, parent_frame)
        canvas.draw()
        return canvas