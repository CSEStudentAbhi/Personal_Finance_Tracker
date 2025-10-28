#!/usr/bin/env python3
"""
Test script to verify the fixes for matplotlib and data issues
"""

import sys
import pandas as pd
import numpy as np
from datetime import datetime

def test_matplotlib_import():
    """Test matplotlib import fix"""
    print("🧪 Testing matplotlib import...")
    try:
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg as FigureCanvasTkinter
        from matplotlib.figure import Figure
        import tkinter as tk
        
        # Create a simple test
        root = tk.Tk()
        root.withdraw()  # Hide window
        
        fig = Figure(figsize=(5, 4))
        ax = fig.add_subplot(1, 1, 1)
        ax.plot([1, 2, 3], [1, 4, 2])
        
        frame = tk.Frame(root)
        canvas = FigureCanvasTkinter(fig, frame)
        
        print("✅ Matplotlib import and canvas creation successful")
        root.destroy()
        return True
        
    except Exception as e:
        print(f"❌ Matplotlib test failed: {e}")
        return False

def test_sample_data_creation():
    """Test sample data creation with all required columns"""
    print("\n🧪 Testing sample data creation...")
    try:
        # Create minimal sample data
        data = {
            'date': [datetime(2023, 1, 1), datetime(2023, 2, 1)],
            'user_id': [1, 2],
            'monthly_income': [5000.0, 6000.0],
            'monthly_expense_total': [4000.0, 4500.0],
            'savings_rate': [0.2, 0.25],
            'credit_score': [750.0, 680.0],
            'debt_to_income_ratio': [0.3, 0.4],
            'loan_payment': [500.0, 600.0],
            'investment_amount': [200.0, 300.0],
            'emergency_fund': [1000.0, 1500.0],
            'transaction_count': [50, 60],
            'fraud_flag': [False, True],
            'discretionary_spending': [800.0, 900.0],
            'essential_spending': [3200.0, 3600.0],
            'category': ['Groceries', 'Transportation'],
            'financial_stress_level': ['Low', 'Medium'],
            'savings_goal_met': [True, False],
            'budget_goal': [4000.0, 4800.0],
            'financial_scenario': ['normal', 'inflation'],
            'subscription_services': [5, 7],
            'rent_or_mortgage': [1200.0, 1400.0],
            'cash_flow_status': ['Positive', 'Positive'],
            'financial_advice_score': [75.5, 68.2],
            'actual_savings': [1000.0, 1500.0],
            'income_type': ['Salary', 'Freelance']
        }
        
        df = pd.DataFrame(data)
        print(f"✅ Sample data created successfully with {len(df)} records")
        print(f"   Columns: {list(df.columns)}")
        return True, df
        
    except Exception as e:
        print(f"❌ Sample data creation failed: {e}")
        return False, None

def test_database_preprocessing():
    """Test database preprocessing with the sample data"""
    print("\n🧪 Testing database preprocessing...")
    try:
        from database_manager import DatabaseManager
        
        # Create sample data
        success, df = test_sample_data_creation()
        if not success:
            return False
        
        # Create database manager instance (without connecting)
        db_manager = DatabaseManager.__new__(DatabaseManager)
        
        # Test preprocessing
        processed_df = db_manager.preprocess_data(df)
        
        print("✅ Database preprocessing successful")
        print(f"   Processed {len(processed_df)} records")
        print(f"   Boolean columns processed: fraud_flag, savings_goal_met")
        return True
        
    except Exception as e:
        print(f"❌ Database preprocessing failed: {e}")
        return False

def test_advanced_analytics_import():
    """Test advanced analytics module import"""
    print("\n🧪 Testing advanced analytics import...")
    try:
        from advanced_analytics import AdvancedAnalytics
        from advanced_visualizer import AdvancedVisualizer
        
        print("✅ Advanced analytics modules imported successfully")
        return True
        
    except Exception as e:
        print(f"❌ Advanced analytics import failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 TESTING FIXES FOR ADVANCED ANALYTICS")
    print("=" * 50)
    
    tests = [
        ("Matplotlib Import", test_matplotlib_import),
        ("Sample Data Creation", lambda: test_sample_data_creation()[0]),
        ("Database Preprocessing", test_database_preprocessing),
        ("Advanced Analytics Import", test_advanced_analytics_import)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    print(f"\n📈 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! The fixes are working correctly.")
        print("\nYou can now run:")
        print("1. python demo_advanced_analytics.py")
        print("2. python main_gui.py")
    else:
        print(f"\n⚠️ {total - passed} tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)