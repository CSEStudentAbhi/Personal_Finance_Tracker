#!/usr/bin/env python3
"""
Compatibility Fix Script for Personal Finance Analytics Dashboard
Handles common compatibility issues with different Python/library versions
"""

import sys
import subprocess
import importlib.util

def check_and_fix_matplotlib():
    """Check matplotlib version and fix compatibility issues"""
    try:
        import matplotlib
        print(f"✅ Matplotlib version: {matplotlib.__version__}")
        
        # Test the correct import
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        print("✅ FigureCanvasTkAgg import successful")
        
        return True
    except ImportError as e:
        print(f"❌ Matplotlib import error: {e}")
        return False

def check_seaborn_style():
    """Fix seaborn style compatibility"""
    try:
        import seaborn as sns
        import matplotlib.pyplot as plt
        
        # Check if old style exists
        try:
            plt.style.use('seaborn-v0_8')
            print("✅ Using seaborn-v0_8 style")
        except OSError:
            try:
                plt.style.use('seaborn')
                print("✅ Using seaborn style")
            except OSError:
                plt.style.use('default')
                print("⚠️  Using default matplotlib style")
        
        return True
    except Exception as e:
        print(f"❌ Seaborn style error: {e}")
        return False

def update_data_visualizer():
    """Update data_visualizer.py for compatibility"""
    try:
        # Read the current file
        with open('data_visualizer.py', 'r') as f:
            content = f.read()
        
        # Check if it needs updating
        if 'seaborn-v0_8' in content:
            # Try to use the style, if it fails, update the file
            try:
                import matplotlib.pyplot as plt
                plt.style.use('seaborn-v0_8')
                print("✅ seaborn-v0_8 style is available")
            except OSError:
                print("⚠️  Updating seaborn style in data_visualizer.py...")
                
                # Replace the style
                updated_content = content.replace("plt.style.use('seaborn-v0_8')", "plt.style.use('seaborn')")
                
                # If seaborn doesn't work either, use default
                try:
                    plt.style.use('seaborn')
                except OSError:
                    updated_content = updated_content.replace("plt.style.use('seaborn')", "plt.style.use('default')")
                    print("⚠️  Using default matplotlib style")
                
                # Write the updated file
                with open('data_visualizer.py', 'w') as f:
                    f.write(updated_content)
                
                print("✅ data_visualizer.py updated for compatibility")
        
        return True
    except Exception as e:
        print(f"❌ Error updating data_visualizer.py: {e}")
        return False

def install_missing_packages():
    """Install any missing packages"""
    required_packages = [
        'pymongo',
        'pandas', 
        'numpy',
        'matplotlib',
        'seaborn'
    ]
    
    missing = []
    for package in required_packages:
        try:
            importlib.import_module(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"📦 Installing missing packages: {', '.join(missing)}")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing)
            print("✅ Missing packages installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install packages: {e}")
            return False
    else:
        print("✅ All required packages are installed")
        return True

def main():
    """Main compatibility fix function"""
    print("🔧 Personal Finance Analytics - Compatibility Fix")
    print("=" * 50)
    
    success = True
    
    # Install missing packages first
    if not install_missing_packages():
        success = False
    
    # Check matplotlib compatibility
    if not check_and_fix_matplotlib():
        success = False
    
    # Check seaborn style compatibility
    if not check_seaborn_style():
        success = False
    
    # Update data visualizer if needed
    if not update_data_visualizer():
        success = False
    
    print("\n" + "=" * 50)
    if success:
        print("✅ All compatibility issues resolved!")
        print("\nYou can now run the application:")
        print("python main_gui.py")
    else:
        print("❌ Some issues remain. Please check the errors above.")
    
    print("=" * 50)

if __name__ == "__main__":
    main()