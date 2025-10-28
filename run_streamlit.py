#!/usr/bin/env python3
"""
Launcher script for Personal Finance Analytics Streamlit Application
"""

import os
import sys
import subprocess
from pathlib import Path

def check_streamlit_dependencies():
    """Check if Streamlit dependencies are installed"""
    required_packages = [
        ('streamlit', 'streamlit'),
        ('plotly', 'plotly'),
        ('pymongo', 'pymongo'),
        ('pandas', 'pandas'),
        ('sklearn', 'scikit-learn')
    ]
    
    missing_packages = []
    
    for import_name, package_name in required_packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name}")
        except ImportError:
            missing_packages.append(package_name)
            print(f"❌ {package_name} - Not installed")
    
    return len(missing_packages) == 0, missing_packages

def check_mongodb():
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

def main():
    """Main launcher function"""
    print("🚀 Personal Finance Analytics - Streamlit Web Application")
    print("=" * 70)
    
    # Check dependencies
    print("📦 Checking dependencies...")
    deps_ok, missing = check_streamlit_dependencies()
    
    if not deps_ok:
        print(f"\n❌ Missing packages: {', '.join(missing)}")
        print("Install missing packages with: pip install -r requirements.txt")
        
        response = input("\nWould you like to install missing dependencies? (y/n): ").lower().strip()
        if response in ['y', 'yes']:
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing)
                print("✅ Dependencies installed successfully")
            except subprocess.CalledProcessError:
                print("❌ Failed to install dependencies")
                return
        else:
            print("❌ Cannot start application without required dependencies")
            return
    
    # Check MongoDB
    print("\n🗄️  Checking MongoDB connection...")
    check_mongodb()
    
    # Check if streamlit_app.py exists
    if not Path("streamlit_app.py").exists():
        print("❌ streamlit_app.py not found!")
        return
    
    print("\n" + "=" * 70)
    print("🌐 Starting Streamlit Web Application...")
    print("📊 The dashboard will open in your default web browser")
    print("🔗 URL: http://localhost:8501")
    print("=" * 70)
    print("\nPress Ctrl+C to stop the server")
    print("Note: Keep this terminal window open while using the application")
    
    try:
        # Launch Streamlit
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'streamlit_app.py',
            '--server.port=8501',
            '--server.address=localhost',
            '--browser.gatherUsageStats=false'
        ])
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Streamlit server stopped by user")
    except FileNotFoundError:
        print("❌ Streamlit not found. Please install with: pip install streamlit")
    except Exception as e:
        print(f"❌ Error starting Streamlit: {e}")

if __name__ == "__main__":
    main()