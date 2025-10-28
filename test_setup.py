#!/usr/bin/env python3
"""
Test Script for Personal Finance Analytics Dashboard
Verifies that all components are working correctly
"""

import sys
import os
import traceback
from datetime import datetime

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing module imports...")
    
    modules_to_test = [
        ('pandas', 'pd'),
        ('numpy', 'np'),
        ('pymongo', 'pymongo'),
        ('matplotlib.pyplot', 'plt'),
        ('seaborn', 'sns'),
        ('tkinter', 'tk'),
        ('datetime', 'datetime')
    ]
    
    failed_imports = []
    
    for module_name, alias in modules_to_test:
        try:
            exec(f"import {module_name} as {alias}")
            print(f"  ✅ {module_name}")
        except ImportError as e:
            print(f"  ❌ {module_name}: {e}")
            failed_imports.append(module_name)
    
    return len(failed_imports) == 0, failed_imports

def test_custom_modules():
    """Test if custom application modules can be imported"""
    print("\\n🔧 Testing custom modules...")
    
    custom_modules = [
        'config',
        'database_manager',
        'data_visualizer'
    ]
    
    failed_modules = []
    
    for module in custom_modules:
        try:
            exec(f"import {module}")
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")
            failed_modules.append(module)
    
    return len(failed_modules) == 0, failed_modules

def test_mongodb_connection():
    """Test MongoDB connection"""
    print("\\n🗄️  Testing MongoDB connection...")
    
    try:
        import pymongo
        from config import Config
        
        client = pymongo.MongoClient(Config.MONGODB_URI, serverSelectionTimeoutMS=3000)
        client.admin.command('ping')
        
        # Test database operations
        db = client[Config.DATABASE_NAME]
        collection = db[Config.COLLECTION_NAME]
        
        # Insert test document
        test_doc = {
            "test": True,
            "timestamp": datetime.now(),
            "message": "Test connection successful"
        }
        
        result = collection.insert_one(test_doc)
        print(f"  ✅ MongoDB connection successful")
        print(f"  ✅ Test document inserted: {result.inserted_id}")
        
        # Clean up test document
        collection.delete_one({"_id": result.inserted_id})
        print(f"  ✅ Test document cleaned up")
        
        client.close()
        return True, None
        
    except Exception as e:
        print(f"  ❌ MongoDB connection failed: {e}")
        return False, str(e)

def test_data_file():
    """Test if sample data file exists and is readable"""
    print("\\n📄 Testing data file...")
    
    data_file = 'personal_finance_tracker_dataset.csv'
    
    if not os.path.exists(data_file):
        print(f"  ❌ Data file not found: {data_file}")
        return False, f"File not found: {data_file}"
    
    try:
        import pandas as pd
        df = pd.read_csv(data_file, nrows=5)  # Read first 5 rows
        print(f"  ✅ Data file readable: {len(df)} sample rows loaded")
        print(f"  ✅ Columns: {list(df.columns)[:5]}...")  # Show first 5 columns
        return True, None
        
    except Exception as e:
        print(f"  ❌ Error reading data file: {e}")
        return False, str(e)

def test_gui_components():
    """Test GUI components without showing window"""
    print("\\n🖥️  Testing GUI components...")
    
    try:
        import tkinter as tk
        from tkinter import ttk
        
        # Create test window (don't show it)
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        # Test basic widgets
        frame = ttk.Frame(root)
        label = ttk.Label(frame, text="Test")
        button = ttk.Button(frame, text="Test Button")
        
        print("  ✅ Tkinter widgets creation successful")
        
        # Test matplotlib with tkinter
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        from matplotlib.figure import Figure
        
        fig = Figure(figsize=(5, 4))
        canvas = FigureCanvasTkAgg(fig, frame)
        
        print("  ✅ Matplotlib-Tkinter integration successful")
        
        root.destroy()
        return True, None
        
    except Exception as e:
        print(f"  ❌ GUI component test failed: {e}")
        return False, str(e)

def test_data_processing():
    """Test basic data processing functionality"""
    print("\\n⚙️  Testing data processing...")
    
    try:
        import pandas as pd
        import numpy as np
        
        # Create sample data
        sample_data = {
            'date': pd.date_range('2023-01-01', periods=10),
            'user_id': range(1, 11),
            'monthly_income': np.random.uniform(3000, 8000, 10),
            'monthly_expense_total': np.random.uniform(2000, 6000, 10),
            'fraud_flag': np.random.choice([True, False], 10),
            'category': np.random.choice(['Food', 'Transport', 'Entertainment'], 10)
        }
        
        df = pd.DataFrame(sample_data)
        
        # Test basic operations
        avg_income = df['monthly_income'].mean()
        fraud_count = df['fraud_flag'].sum()
        categories = df['category'].unique()
        
        print(f"  ✅ Sample data created: {len(df)} records")
        print(f"  ✅ Average income: ${avg_income:.2f}")
        print(f"  ✅ Fraud incidents: {fraud_count}")
        print(f"  ✅ Categories: {list(categories)}")
        
        return True, None
        
    except Exception as e:
        print(f"  ❌ Data processing test failed: {e}")
        return False, str(e)

def run_comprehensive_test():
    """Run all tests and provide summary"""
    print("=" * 60)
    print("🚀 Personal Finance Analytics - System Test")
    print("=" * 60)
    
    test_results = []
    
    # Run all tests
    tests = [
        ("Module Imports", test_imports),
        ("Custom Modules", test_custom_modules),
        ("MongoDB Connection", test_mongodb_connection),
        ("Data File", test_data_file),
        ("GUI Components", test_gui_components),
        ("Data Processing", test_data_processing)
    ]
    
    for test_name, test_func in tests:
        try:
            success, error = test_func()
            test_results.append((test_name, success, error))
        except Exception as e:
            print(f"\\n❌ {test_name} test crashed: {e}")
            test_results.append((test_name, False, str(e)))
    
    # Print summary
    print("\\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, success, error in test_results:
        if success:
            print(f"✅ {test_name}: PASSED")
            passed += 1
        else:
            print(f"❌ {test_name}: FAILED")
            if error:
                print(f"   Error: {error}")
            failed += 1
    
    print(f"\\n📈 Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("\\n🎉 All tests passed! Your system is ready to run the application.")
        print("\\nNext steps:")
        print("1. Start MongoDB if not running: mongod")
        print("2. Launch the application: python main_gui.py")
        print("3. Or use the launcher: python run_application.py")
    else:
        print("\\n⚠️  Some tests failed. Please address the issues before running the application.")
        print("\\nTroubleshooting:")
        print("1. Install missing dependencies: pip install -r requirements.txt")
        print("2. Start MongoDB service")
        print("3. Check file permissions and paths")
    
    return failed == 0

def main():
    """Main test function"""
    try:
        success = run_comprehensive_test()
        
        print("\\n" + "=" * 60)
        input("Press Enter to exit...")
        
        return 0 if success else 1
        
    except KeyboardInterrupt:
        print("\\n\\n⏹️  Test interrupted by user")
        return 1
    except Exception as e:
        print(f"\\n\\n💥 Unexpected error during testing: {e}")
        print("\\nFull traceback:")
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())