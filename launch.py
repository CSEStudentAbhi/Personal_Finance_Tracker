#!/usr/bin/env python3
"""
Simple Launcher for Personal Finance Analytics Dashboard
Automatically handles compatibility issues and starts the application
"""

import sys
import os

def fix_imports():
    """Fix common import issues"""
    try:
        # Test matplotlib import
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        print("✅ Matplotlib imports working correctly")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please run: pip install matplotlib")
        return False

def main():
    """Main launcher"""
    print("🚀 Personal Finance Analytics Dashboard")
    print("=" * 40)
    
    # Check imports
    if not fix_imports():
        input("Press Enter to exit...")
        return
    
    # Check if main GUI exists
    if not os.path.exists('main_gui.py'):
        print("❌ main_gui.py not found in current directory")
        input("Press Enter to exit...")
        return
    
    print("✅ Starting application...")
    
    try:
        # Import and run the application
        import main_gui
        main_gui.main()
    except Exception as e:
        print(f"❌ Application error: {e}")
        print("\nTroubleshooting steps:")
        print("1. Ensure MongoDB is running: mongod")
        print("2. Install dependencies: pip install pymongo pandas matplotlib seaborn numpy")
        print("3. Check that all files are in the current directory")
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()