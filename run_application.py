#!/usr/bin/env python3
"""
Application Launcher for Personal Finance Analytics Dashboard
This script provides a convenient way to start the application with proper error handling
"""

import sys
import os
import subprocess
import importlib.util

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python version: {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'pymongo', 'pandas', 'numpy', 'matplotlib', 
        'seaborn', 'tkinter', 'datetime'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'tkinter':
                import tkinter
            else:
                importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} - Not installed")
    
    if missing_packages:
        print(f"\\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Install missing packages with: pip install -r requirements.txt")
        return False
    
    return True

def check_mongodb_connection():
    """Check if MongoDB is accessible"""
    try:
        import pymongo
        client = pymongo.MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=2000)
        client.admin.command('ping')
        print("✅ MongoDB connection successful")
        client.close()
        return True
    except Exception as e:
        print(f"⚠️  MongoDB connection failed: {e}")
        print("Note: You can still start the application and connect later")
        return False

def check_data_file():
    """Check if the sample data file exists"""
    data_file = 'personal_finance_tracker_dataset.csv'
    if os.path.exists(data_file):
        print(f"✅ Data file found: {data_file}")
        return True
    else:
        print(f"⚠️  Data file not found: {data_file}")
        print("You can import data later using the GUI")
        return False

def install_dependencies():
    """Install required dependencies"""
    print("\\n🔧 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def main():
    """Main launcher function"""
    print("=" * 60)
    print("🚀 Personal Finance Analytics Dashboard Launcher")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        input("Press Enter to exit...")
        return
    
    print("\\n📦 Checking dependencies...")
    deps_ok = check_dependencies()
    
    if not deps_ok:
        print("\\n❓ Would you like to install missing dependencies? (y/n): ", end="")
        response = input().lower().strip()
        if response in ['y', 'yes']:
            if install_dependencies():
                print("\\n✅ Dependencies installed. Please restart the launcher.")
            else:
                print("\\n❌ Failed to install dependencies. Please install manually.")
            input("Press Enter to exit...")
            return
        else:
            print("\\n❌ Cannot start application without required dependencies.")
            input("Press Enter to exit...")
            return
    
    print("\\n🗄️  Checking MongoDB connection...")
    check_mongodb_connection()
    
    print("\\n📄 Checking data file...")
    check_data_file()
    
    print("\\n" + "=" * 60)
    print("🎯 Starting Personal Finance Analytics Dashboard...")
    print("=" * 60)
    
    try:
        # Import and run the main application
        from main_gui import main as run_gui
        run_gui()
        
    except ImportError as e:
        print(f"❌ Failed to import main application: {e}")
        print("Ensure all application files are in the current directory")
        input("Press Enter to exit...")
        
    except Exception as e:
        print(f"❌ Application error: {e}")
        print("Check the error log for more details")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()