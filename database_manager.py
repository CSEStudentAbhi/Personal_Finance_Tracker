"""
MongoDB Database Manager for Personal Finance Analytics
Handles all database operations including connection, data import, and queries
"""

import pandas as pd
import pymongo
from pymongo import MongoClient, ASCENDING, DESCENDING
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Any, Optional
from config import Config

class DatabaseManager:
    def __init__(self):
        """Initialize MongoDB connection and setup database"""
        self.client = None
        self.db = None
        self.collection = None
        self.connect()
        
    def connect(self):
        """Establish connection to MongoDB"""
        try:
            self.client = MongoClient(Config.MONGODB_URI)
            self.db = self.client[Config.DATABASE_NAME]
            self.collection = self.db[Config.COLLECTION_NAME]
            
            # Test connection
            self.client.admin.command('ping')
            print("✓ Connected to MongoDB successfully")
            
            # Create indexes for better query performance
            self.create_indexes()
            
        except Exception as e:
            print(f"✗ MongoDB connection failed: {e}")
            raise
    
    def create_indexes(self):
        """Create database indexes for optimized queries"""
        try:
            # Create compound indexes for common queries
            self.collection.create_index([("user_id", ASCENDING), ("date", DESCENDING)])
            self.collection.create_index([("date", DESCENDING)])
            self.collection.create_index([("fraud_flag", ASCENDING)])
            self.collection.create_index([("financial_stress_level", ASCENDING)])
            self.collection.create_index([("category", ASCENDING)])
            self.collection.create_index([("cash_flow_status", ASCENDING)])
            
            print("✓ Database indexes created successfully")
        except Exception as e:
            print(f"Warning: Index creation failed: {e}")
    
    def import_csv_data(self, csv_file_path: str) -> Dict[str, Any]:
        """Import data from CSV file to MongoDB with data validation"""
        try:
            # Read CSV file
            df = pd.read_csv(csv_file_path)
            print(f"✓ Loaded {len(df)} records from CSV")
            
            # Data preprocessing and validation
            df = self.preprocess_data(df)
            
            # Clear existing data (optional - comment out for append mode)
            # self.collection.delete_many({})
            
            # Convert DataFrame to dictionary records
            records = df.to_dict('records')
            
            # Batch insert for better performance
            batch_size = Config.BATCH_SIZE
            inserted_count = 0
            
            for i in range(0, len(records), batch_size):
                batch = records[i:i + batch_size]
                try:
                    result = self.collection.insert_many(batch, ordered=False)
                    inserted_count += len(result.inserted_ids)
                except pymongo.errors.BulkWriteError as e:
                    # Handle duplicate key errors gracefully
                    inserted_count += len(e.details['writeErrors'])
            
            stats = {
                'total_records': len(df),
                'inserted_records': inserted_count,
                'collection_size': self.collection.count_documents({}),
                'import_date': datetime.now()
            }
            
            print(f"✓ Data import completed: {stats}")
            return stats
            
        except Exception as e:
            print(f"✗ Data import failed: {e}")
            raise
    
    def preprocess_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and preprocess the data before database insertion"""
        # Convert date column to datetime
        df['date'] = pd.to_datetime(df['date'])
        
        # Handle missing values
        numeric_columns = df.select_dtypes(include=['float64', 'int64']).columns
        df[numeric_columns] = df[numeric_columns].fillna(0)
        
        # Convert boolean flags to proper boolean type (only if columns exist)
        if 'fraud_flag' in df.columns:
            df['fraud_flag'] = df['fraud_flag'].astype(bool)
        
        if 'savings_goal_met' in df.columns:
            df['savings_goal_met'] = df['savings_goal_met'].astype(bool)
        
        # Add derived fields for analytics
        df['month_year'] = df['date'].dt.to_period('M').astype(str)
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['quarter'] = df['date'].dt.quarter
        
        # Calculate additional metrics
        df['expense_ratio'] = df['monthly_expense_total'] / df['monthly_income']
        df['savings_amount'] = df['monthly_income'] - df['monthly_expense_total']
        
        return df
    
    def get_user_summary(self, user_id: int) -> Dict[str, Any]:
        """Get comprehensive summary for a specific user"""
        pipeline = [
            {"$match": {"user_id": user_id}},
            {"$group": {
                "_id": "$user_id",
                "total_records": {"$sum": 1},
                "avg_income": {"$avg": "$monthly_income"},
                "avg_expenses": {"$avg": "$monthly_expense_total"},
                "avg_savings_rate": {"$avg": "$savings_rate"},
                "avg_credit_score": {"$avg": "$credit_score"},
                "total_fraud_incidents": {"$sum": {"$cond": ["$fraud_flag", 1, 0]}},
                "avg_stress_level": {"$avg": "$financial_stress_level"},
                "latest_record": {"$max": "$date"}
            }}
        ]
        
        result = list(self.collection.aggregate(pipeline))
        return result[0] if result else {}
    
    def get_fraud_analysis(self) -> List[Dict[str, Any]]:
        """Analyze fraud patterns across users and time"""
        pipeline = [
            {"$match": {"fraud_flag": True}},
            {"$group": {
                "_id": {
                    "month_year": "$month_year",
                    "category": "$category"
                },
                "fraud_count": {"$sum": 1},
                "avg_transaction_amount": {"$avg": "$monthly_expense_total"},
                "affected_users": {"$addToSet": "$user_id"}
            }},
            {"$sort": {"_id.month_year": -1}}
        ]
        
        return list(self.collection.aggregate(pipeline))
    
    def get_financial_stress_analysis(self) -> List[Dict[str, Any]]:
        """Analyze financial stress levels and patterns"""
        pipeline = [
            {"$group": {
                "_id": "$financial_stress_level",
                "user_count": {"$sum": 1},
                "avg_income": {"$avg": "$monthly_income"},
                "avg_debt_ratio": {"$avg": "$debt_to_income_ratio"},
                "avg_credit_score": {"$avg": "$credit_score"}
            }},
            {"$sort": {"_id": 1}}
        ]
        
        return list(self.collection.aggregate(pipeline))
    
    def get_category_spending_trends(self, start_date: datetime = None, end_date: datetime = None) -> List[Dict[str, Any]]:
        """Get spending trends by category over time"""
        match_filter = {}
        if start_date and end_date:
            match_filter["date"] = {"$gte": start_date, "$lte": end_date}
        
        pipeline = [
            {"$match": match_filter},
            {"$group": {
                "_id": {
                    "category": "$category",
                    "month_year": "$month_year"
                },
                "total_spending": {"$sum": "$monthly_expense_total"},
                "avg_spending": {"$avg": "$monthly_expense_total"},
                "user_count": {"$sum": 1}
            }},
            {"$sort": {"_id.month_year": 1, "_id.category": 1}}
        ]
        
        return list(self.collection.aggregate(pipeline))
    
    def get_dashboard_metrics(self) -> Dict[str, Any]:
        """Get key metrics for dashboard overview"""
        total_users = self.collection.distinct("user_id")
        total_records = self.collection.count_documents({})
        
        # Fraud statistics
        fraud_count = self.collection.count_documents({"fraud_flag": True})
        fraud_rate = (fraud_count / total_records * 100) if total_records > 0 else 0
        
        # Financial health metrics
        high_stress_count = self.collection.count_documents({"financial_stress_level": {"$gte": Config.HIGH_STRESS_THRESHOLD}})
        low_credit_count = self.collection.count_documents({"credit_score": {"$lt": Config.LOW_CREDIT_SCORE_THRESHOLD}})
        
        # Average metrics
        avg_pipeline = [
            {"$group": {
                "_id": None,
                "avg_income": {"$avg": "$monthly_income"},
                "avg_expenses": {"$avg": "$monthly_expense_total"},
                "avg_savings_rate": {"$avg": "$savings_rate"},
                "avg_credit_score": {"$avg": "$credit_score"}
            }}
        ]
        
        avg_result = list(self.collection.aggregate(avg_pipeline))
        avg_metrics = avg_result[0] if avg_result else {}
        
        return {
            "total_users": len(total_users),
            "total_records": total_records,
            "fraud_incidents": fraud_count,
            "fraud_rate": round(fraud_rate, 2),
            "high_stress_users": high_stress_count,
            "low_credit_users": low_credit_count,
            "avg_income": round(avg_metrics.get("avg_income", 0), 2),
            "avg_expenses": round(avg_metrics.get("avg_expenses", 0), 2),
            "avg_savings_rate": round(avg_metrics.get("avg_savings_rate", 0), 3),
            "avg_credit_score": round(avg_metrics.get("avg_credit_score", 0), 0)
        }
    
    def close_connection(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            print("✓ MongoDB connection closed")
    
    def import_csv_data_from_dataframe(self, df):
        """Import data from pandas DataFrame to MongoDB"""
        try:
            # Data preprocessing
            df = self.preprocess_data(df)
            
            # Convert DataFrame to dictionary records
            records = df.to_dict('records')
            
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