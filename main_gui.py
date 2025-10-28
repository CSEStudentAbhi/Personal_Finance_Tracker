"""
Main GUI Application for Personal Finance Analytics Dashboard
Built with Tkinter for cross-platform compatibility
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import sys
import os

# Import custom modules
from database_manager import DatabaseManager
from data_visualizer import DataVisualizer
from advanced_analytics import AdvancedAnalytics
from advanced_visualizer import AdvancedVisualizer
from config import Config

class PersonalFinanceGUI:
    def __init__(self):
        """Initialize the main GUI application"""
        self.root = tk.Tk()
        self.root.title(Config.APP_TITLE)
        self.root.geometry(f"{Config.WINDOW_WIDTH}x{Config.WINDOW_HEIGHT}")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize components
        self.db_manager = None
        self.visualizer = DataVisualizer()
        self.advanced_analytics = None
        self.advanced_visualizer = AdvancedVisualizer()
        self.current_canvas = None
        
        # GUI State
        self.selected_user_id = tk.StringVar()
        self.selected_category = tk.StringVar()
        self.date_from = tk.StringVar()
        self.date_to = tk.StringVar()
        
        # Setup GUI
        self.setup_styles()
        self.create_menu()
        self.create_main_layout()
        self.setup_initial_state()
        
    def setup_styles(self):
        """Configure ttk styles for better appearance"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), background='#f0f0f0')
        style.configure('Heading.TLabel', font=('Arial', 12, 'bold'), background='#f0f0f0')
        style.configure('Status.TLabel', font=('Arial', 10), background='#f0f0f0')
        
    def create_menu(self):
        """Create application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Import CSV Data", command=self.import_csv_data)
        file_menu.add_command(label="Export Report", command=self.export_report)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing)
        
        # Database menu
        db_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Database", menu=db_menu)
        db_menu.add_command(label="Connect to MongoDB", command=self.connect_database)
        db_menu.add_command(label="Database Status", command=self.show_database_status)
        db_menu.add_command(label="Clear Database", command=self.clear_database)
        
        # Analytics menu
        analytics_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Analytics", menu=analytics_menu)
        analytics_menu.add_command(label="Dashboard Overview", command=self.show_dashboard_overview)
        analytics_menu.add_command(label="Fraud Analysis", command=self.show_fraud_analysis)
        analytics_menu.add_command(label="Spending Trends", command=self.show_spending_trends)
        analytics_menu.add_command(label="Financial Stress Analysis", command=self.show_stress_analysis)
        
        # Advanced Analytics submenu
        advanced_menu = tk.Menu(analytics_menu, tearoff=0)
        analytics_menu.add_cascade(label="Advanced Analytics", menu=advanced_menu)
        advanced_menu.add_command(label="ML Fraud Detection", command=self.show_ml_fraud_detection)
        advanced_menu.add_command(label="Customer Segmentation", command=self.show_customer_segmentation)
        advanced_menu.add_command(label="Predictive Modeling", command=self.show_predictive_modeling)
        advanced_menu.add_command(label="Correlation Analysis", command=self.show_correlation_analysis)
        advanced_menu.add_command(label="Time Series Analysis", command=self.show_time_series_analysis)
        advanced_menu.add_command(label="Risk Assessment", command=self.show_risk_assessment)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
        help_menu.add_command(label="User Guide", command=self.show_user_guide)
    
    def create_main_layout(self):
        """Create the main application layout"""
        # Create main container with paned window
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left panel for controls and filters
        self.create_control_panel(main_paned)
        
        # Right panel for visualizations
        self.create_visualization_panel(main_paned)
        
        # Bottom status bar
        self.create_status_bar()
    
    def create_control_panel(self, parent):
        """Create left control panel with filters and options"""
        control_frame = ttk.Frame(parent, width=300)
        control_frame.pack_propagate(False)
        parent.add(control_frame, weight=1)
        
        # Title
        ttk.Label(control_frame, text="Analytics Controls", style='Title.TLabel').pack(pady=(10, 20))
        
        # Database connection section
        db_frame = ttk.LabelFrame(control_frame, text="Database Connection", padding=10)
        db_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(db_frame, text="Connect to MongoDB", command=self.connect_database).pack(fill=tk.X, pady=2)
        ttk.Button(db_frame, text="Import CSV Data", command=self.import_csv_data).pack(fill=tk.X, pady=2)
        
        self.connection_status = ttk.Label(db_frame, text="Not Connected", style='Status.TLabel')
        self.connection_status.pack(pady=5)
        
        # Filters section
        filter_frame = ttk.LabelFrame(control_frame, text="Data Filters", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # User ID filter
        ttk.Label(filter_frame, text="User ID:").pack(anchor=tk.W)
        user_combo = ttk.Combobox(filter_frame, textvariable=self.selected_user_id, width=25)
        user_combo.pack(fill=tk.X, pady=2)
        self.user_combo = user_combo
        
        # Category filter
        ttk.Label(filter_frame, text="Category:").pack(anchor=tk.W, pady=(10, 0))
        category_combo = ttk.Combobox(filter_frame, textvariable=self.selected_category, width=25)
        category_combo.pack(fill=tk.X, pady=2)
        self.category_combo = category_combo
        
        # Date range filters
        ttk.Label(filter_frame, text="Date From:").pack(anchor=tk.W, pady=(10, 0))
        date_from_entry = ttk.Entry(filter_frame, textvariable=self.date_from, width=25)
        date_from_entry.pack(fill=tk.X, pady=2)
        
        ttk.Label(filter_frame, text="Date To:").pack(anchor=tk.W, pady=(5, 0))
        date_to_entry = ttk.Entry(filter_frame, textvariable=self.date_to, width=25)
        date_to_entry.pack(fill=tk.X, pady=2)
        
        ttk.Button(filter_frame, text="Apply Filters", command=self.apply_filters).pack(fill=tk.X, pady=(10, 0))
        ttk.Button(filter_frame, text="Clear Filters", command=self.clear_filters).pack(fill=tk.X, pady=2)
        
        # Analytics section
        analytics_frame = ttk.LabelFrame(control_frame, text="Analytics Views", padding=10)
        analytics_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(analytics_frame, text="Dashboard Overview", command=self.show_dashboard_overview).pack(fill=tk.X, pady=2)
        ttk.Button(analytics_frame, text="Fraud Analysis", command=self.show_fraud_analysis).pack(fill=tk.X, pady=2)
        ttk.Button(analytics_frame, text="Spending Trends", command=self.show_spending_trends).pack(fill=tk.X, pady=2)
        ttk.Button(analytics_frame, text="Stress Analysis", command=self.show_stress_analysis).pack(fill=tk.X, pady=2)
        ttk.Button(analytics_frame, text="User Profile", command=self.show_user_profile).pack(fill=tk.X, pady=2)
        
        # Advanced Analytics section
        advanced_frame = ttk.LabelFrame(control_frame, text="Advanced Analytics (ML)", padding=10)
        advanced_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(advanced_frame, text="ML Fraud Detection", command=self.show_ml_fraud_detection).pack(fill=tk.X, pady=2)
        ttk.Button(advanced_frame, text="Customer Segmentation", command=self.show_customer_segmentation).pack(fill=tk.X, pady=2)
        ttk.Button(advanced_frame, text="Predictive Modeling", command=self.show_predictive_modeling).pack(fill=tk.X, pady=2)
        ttk.Button(advanced_frame, text="Correlation Analysis", command=self.show_correlation_analysis).pack(fill=tk.X, pady=2)
        ttk.Button(advanced_frame, text="Time Series Analysis", command=self.show_time_series_analysis).pack(fill=tk.X, pady=2)
        ttk.Button(advanced_frame, text="Risk Assessment", command=self.show_risk_assessment).pack(fill=tk.X, pady=2)
        
        # Real-time monitoring section
        monitoring_frame = ttk.LabelFrame(control_frame, text="Real-time Monitoring", padding=10)
        monitoring_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(monitoring_frame, text="Refresh Data", command=self.refresh_data).pack(fill=tk.X, pady=2)
        ttk.Button(monitoring_frame, text="Auto-refresh ON/OFF", command=self.toggle_auto_refresh).pack(fill=tk.X, pady=2)
        
        self.auto_refresh_status = ttk.Label(monitoring_frame, text="Auto-refresh: OFF", style='Status.TLabel')
        self.auto_refresh_status.pack(pady=5)
        
        # Log section
        log_frame = ttk.LabelFrame(control_frame, text="Activity Log", padding=5)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.log_text = ScrolledText(log_frame, height=8, width=35, font=('Consolas', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
    def create_visualization_panel(self, parent):
        """Create right panel for data visualizations"""
        viz_frame = ttk.Frame(parent)
        parent.add(viz_frame, weight=3)
        
        # Visualization title
        self.viz_title = ttk.Label(viz_frame, text="Personal Finance Analytics Dashboard", style='Title.TLabel')
        self.viz_title.pack(pady=10)
        
        # Chart container
        self.chart_frame = ttk.Frame(viz_frame, relief=tk.SUNKEN, borderwidth=2)
        self.chart_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Initial welcome message
        welcome_label = ttk.Label(self.chart_frame, 
                                 text="Welcome to Personal Finance Analytics\\n\\nConnect to MongoDB and import data to begin analysis",
                                 font=('Arial', 14), justify=tk.CENTER)
        welcome_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
    def create_status_bar(self):
        """Create bottom status bar"""
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Connect to database to begin")
        
        status_label = ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_label.pack(fill=tk.X, padx=5, pady=2)
        
        # Add timestamp
        self.timestamp_var = tk.StringVar()
        timestamp_label = ttk.Label(status_frame, textvariable=self.timestamp_var, relief=tk.SUNKEN, anchor=tk.E)
        timestamp_label.pack(side=tk.RIGHT, padx=5, pady=2)
        
        self.update_timestamp()
    
    def setup_initial_state(self):
        """Setup initial application state"""
        self.auto_refresh_enabled = False
        self.log_message("Application started successfully")
        
        # Set default date range (last 30 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        self.date_from.set(start_date.strftime("%Y-%m-%d"))
        self.date_to.set(end_date.strftime("%Y-%m-%d"))
    
    def log_message(self, message: str):
        """Add message to activity log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        # Update status bar
        self.status_var.set(message)
        self.update_timestamp()
    
    def update_timestamp(self):
        """Update timestamp in status bar"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.timestamp_var.set(current_time)
        
        # Schedule next update
        self.root.after(1000, self.update_timestamp)
    
    def connect_database(self):
        """Connect to MongoDB database"""
        def connect_thread():
            try:
                self.log_message("Connecting to MongoDB...")
                self.db_manager = DatabaseManager()
                
                # Update UI on successful connection
                self.root.after(0, self.on_database_connected)
                
            except Exception as e:
                error_msg = f"Database connection failed: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
                self.root.after(0, lambda: messagebox.showerror("Connection Error", error_msg))
        
        # Run connection in separate thread to prevent GUI freezing
        threading.Thread(target=connect_thread, daemon=True).start()
    
    def on_database_connected(self):
        """Handle successful database connection"""
        self.connection_status.config(text="Connected ✓", foreground="green")
        self.log_message("Successfully connected to MongoDB")
        
        # Initialize advanced analytics
        self.advanced_analytics = AdvancedAnalytics(self.db_manager)
        
        # Load filter options
        self.load_filter_options()
    
    def load_filter_options(self):
        """Load available filter options from database"""
        if not self.db_manager:
            return
        
        try:
            # Load unique user IDs
            user_ids = self.db_manager.collection.distinct("user_id")
            self.user_combo['values'] = ['All'] + [str(uid) for uid in sorted(user_ids)]
            
            # Load unique categories
            categories = self.db_manager.collection.distinct("category")
            self.category_combo['values'] = ['All'] + sorted(categories)
            
            # Set default values
            self.selected_user_id.set('All')
            self.selected_category.set('All')
            
            self.log_message(f"Loaded {len(user_ids)} users and {len(categories)} categories")
            
        except Exception as e:
            self.log_message(f"Error loading filter options: {str(e)}")
    
    def import_csv_data(self):
        """Import data from CSV file"""
        if not self.db_manager:
            messagebox.showwarning("Database Error", "Please connect to database first")
            return
        
        # Ask user to select CSV file
        file_path = filedialog.askopenfilename(
            title="Select CSV File",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=Config.CSV_FILE_PATH
        )
        
        if not file_path:
            return
        
        def import_thread():
            try:
                self.root.after(0, lambda: self.log_message("Starting data import..."))
                
                # Import data
                stats = self.db_manager.import_csv_data(file_path)
                
                # Update UI with results
                success_msg = f"Import completed: {stats['inserted_records']} records imported"
                self.root.after(0, lambda: self.log_message(success_msg))
                self.root.after(0, lambda: messagebox.showinfo("Import Complete", success_msg))
                
                # Reload filter options
                self.root.after(0, self.load_filter_options)
                
            except Exception as e:
                error_msg = f"Import failed: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
                self.root.after(0, lambda: messagebox.showerror("Import Error", error_msg))
        
        threading.Thread(target=import_thread, daemon=True).start()
    
    def show_dashboard_overview(self):
        """Display dashboard overview with key metrics"""
        if not self.db_manager:
            messagebox.showwarning("Database Error", "Please connect to database first")
            return
        
        def load_dashboard():
            try:
                self.log_message("Loading dashboard overview...")
                
                # Get dashboard metrics
                metrics = self.db_manager.get_dashboard_metrics()
                
                # Update visualization
                self.root.after(0, lambda: self.update_visualization("Dashboard Overview", metrics, "dashboard"))
                
            except Exception as e:
                error_msg = f"Error loading dashboard: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_dashboard, daemon=True).start()
    
    def show_fraud_analysis(self):
        """Display fraud analysis visualization"""
        if not self.db_manager:
            messagebox.showwarning("Database Error", "Please connect to database first")
            return
        
        def load_fraud_analysis():
            try:
                self.log_message("Loading fraud analysis...")
                
                fraud_data = self.db_manager.get_fraud_analysis()
                
                self.root.after(0, lambda: self.update_visualization("Fraud Analysis", fraud_data, "fraud"))
                
            except Exception as e:
                error_msg = f"Error loading fraud analysis: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_fraud_analysis, daemon=True).start()
    
    def show_spending_trends(self):
        """Display spending trends visualization"""
        if not self.db_manager:
            messagebox.showwarning("Database Error", "Please connect to database first")
            return
        
        def load_spending_trends():
            try:
                self.log_message("Loading spending trends...")
                
                # Parse date filters
                start_date = None
                end_date = None
                
                try:
                    if self.date_from.get():
                        start_date = datetime.strptime(self.date_from.get(), "%Y-%m-%d")
                    if self.date_to.get():
                        end_date = datetime.strptime(self.date_to.get(), "%Y-%m-%d")
                except ValueError:
                    self.root.after(0, lambda: self.log_message("Invalid date format. Using all data."))
                
                trends_data = self.db_manager.get_category_spending_trends(start_date, end_date)
                
                self.root.after(0, lambda: self.update_visualization("Spending Trends", trends_data, "trends"))
                
            except Exception as e:
                error_msg = f"Error loading spending trends: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_spending_trends, daemon=True).start()
    
    def show_stress_analysis(self):
        """Display financial stress analysis"""
        if not self.db_manager:
            messagebox.showwarning("Database Error", "Please connect to database first")
            return
        
        def load_stress_analysis():
            try:
                self.log_message("Loading financial stress analysis...")
                
                stress_data = self.db_manager.get_financial_stress_analysis()
                
                self.root.after(0, lambda: self.update_visualization("Financial Stress Analysis", stress_data, "stress"))
                
            except Exception as e:
                error_msg = f"Error loading stress analysis: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_stress_analysis, daemon=True).start()
    
    def show_user_profile(self):
        """Display individual user profile"""
        if not self.db_manager:
            messagebox.showwarning("Database Error", "Please connect to database first")
            return
        
        user_id = self.selected_user_id.get()
        if not user_id or user_id == 'All':
            messagebox.showwarning("Selection Error", "Please select a specific user ID")
            return
        
        def load_user_profile():
            try:
                self.log_message(f"Loading profile for user {user_id}...")
                
                user_data = self.db_manager.get_user_summary(int(user_id))
                
                self.root.after(0, lambda: self.update_visualization(f"User {user_id} Profile", user_data, "user"))
                
            except Exception as e:
                error_msg = f"Error loading user profile: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_user_profile, daemon=True).start()
    
    def update_visualization(self, title: str, data: Any, chart_type: str):
        """Update the visualization panel with new chart"""
        # Clear existing chart
        if self.current_canvas:
            self.current_canvas.get_tk_widget().destroy()
        
        # Clear chart frame
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
        
        # Update title
        self.viz_title.config(text=title)
        
        # Create new chart based on type
        try:
            if chart_type == "dashboard":
                self.current_canvas = self.visualizer.create_dashboard_overview_chart(self.chart_frame, data)
            elif chart_type == "fraud":
                self.current_canvas = self.visualizer.create_fraud_analysis_chart(self.chart_frame, data)
            elif chart_type == "trends":
                self.current_canvas = self.visualizer.create_spending_trends_chart(self.chart_frame, data)
            elif chart_type == "stress":
                self.current_canvas = self.visualizer.create_financial_stress_chart(self.chart_frame, data)
            elif chart_type == "user":
                self.current_canvas = self.visualizer.create_user_profile_chart(self.chart_frame, data)
            elif chart_type == "ml_fraud":
                self.current_canvas = self.advanced_visualizer.create_fraud_detection_dashboard(self.chart_frame, data)
            elif chart_type == "segmentation":
                self.current_canvas = self.advanced_visualizer.create_customer_segmentation_chart(self.chart_frame, data)
            elif chart_type == "prediction":
                self.current_canvas = self.advanced_visualizer.create_predictive_modeling_chart(self.chart_frame, data)
            elif chart_type == "correlation":
                self.current_canvas = self.advanced_visualizer.create_correlation_heatmap(self.chart_frame, data)
            elif chart_type == "time_series":
                self.current_canvas = self.advanced_visualizer.create_time_series_analysis_chart(self.chart_frame, data)
            elif chart_type == "risk":
                self.current_canvas = self.advanced_visualizer.create_risk_assessment_chart(self.chart_frame, data)
            
            # Pack the canvas
            if self.current_canvas:
                self.current_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
            self.log_message(f"Visualization updated: {title}")
            
        except Exception as e:
            self.log_message(f"Error creating visualization: {str(e)}")
            # Show error message in chart area
            error_label = ttk.Label(self.chart_frame, text=f"Error loading chart: {str(e)}", 
                                   font=('Arial', 12), foreground='red', justify=tk.CENTER)
            error_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    
    def apply_filters(self):
        """Apply current filter settings"""
        self.log_message("Filters applied - refresh visualization to see changes")
    
    def clear_filters(self):
        """Clear all filter settings"""
        self.selected_user_id.set('All')
        self.selected_category.set('All')
        self.date_from.set('')
        self.date_to.set('')
        self.log_message("Filters cleared")
    
    def refresh_data(self):
        """Refresh current visualization"""
        self.log_message("Refreshing data...")
        # Re-trigger the current view (this is a simplified approach)
        # In a real application, you'd track the current view and refresh it
    
    def toggle_auto_refresh(self):
        """Toggle auto-refresh functionality"""
        self.auto_refresh_enabled = not self.auto_refresh_enabled
        status = "ON" if self.auto_refresh_enabled else "OFF"
        self.auto_refresh_status.config(text=f"Auto-refresh: {status}")
        self.log_message(f"Auto-refresh turned {status}")
    
    def show_database_status(self):
        """Show database connection status and statistics"""
        if not self.db_manager:
            messagebox.showinfo("Database Status", "Not connected to database")
            return
        
        try:
            metrics = self.db_manager.get_dashboard_metrics()
            status_msg = f"""Database Status: Connected ✓
            
Total Users: {metrics.get('total_users', 0)}
Total Records: {metrics.get('total_records', 0)}
Fraud Incidents: {metrics.get('fraud_incidents', 0)}
Average Income: ${metrics.get('avg_income', 0):,.2f}
Average Credit Score: {metrics.get('avg_credit_score', 0):.0f}"""
            
            messagebox.showinfo("Database Status", status_msg)
            
        except Exception as e:
            messagebox.showerror("Database Error", f"Error retrieving status: {str(e)}")
    
    def clear_database(self):
        """Clear all data from database"""
        if not self.db_manager:
            messagebox.showwarning("Database Error", "Please connect to database first")
            return
        
        if messagebox.askyesno("Confirm Clear", "Are you sure you want to clear all data from the database?"):
            try:
                result = self.db_manager.collection.delete_many({})
                self.log_message(f"Database cleared: {result.deleted_count} records removed")
                messagebox.showinfo("Database Cleared", f"Removed {result.deleted_count} records")
            except Exception as e:
                error_msg = f"Error clearing database: {str(e)}"
                self.log_message(error_msg)
                messagebox.showerror("Clear Error", error_msg)
    
    def export_report(self):
        """Export current analysis as report"""
        # This would implement report generation functionality
        messagebox.showinfo("Export Report", "Report export functionality would be implemented here")
    
    def show_about(self):
        """Show about dialog"""
        about_text = f"""{Config.APP_TITLE}
Version {Config.APP_VERSION}

A comprehensive Big Data analytics application for personal finance tracking.

Features:
• MongoDB integration for scalable data storage
• Real-time analytics and visualization
• Fraud detection and monitoring
• Financial stress level analysis
• Interactive dashboards and filters

Built with Python, Tkinter, MongoDB, and Matplotlib."""
        
        messagebox.showinfo("About", about_text)
    
    def show_user_guide(self):
        """Show user guide"""
        guide_text = """User Guide - Quick Start:

1. Connect to Database:
   - Click 'Connect to MongoDB' to establish connection
   - Ensure MongoDB is running on localhost:27017

2. Import Data:
   - Use 'Import CSV Data' to load your financial data
   - Select the CSV file when prompted

3. Explore Analytics:
   - Use the Analytics Views buttons to explore different visualizations
   - Apply filters to focus on specific users, categories, or date ranges

4. Monitor in Real-time:
   - Use 'Refresh Data' to update visualizations
   - Enable auto-refresh for continuous monitoring

5. Fraud Detection:
   - View 'Fraud Analysis' to identify suspicious patterns
   - Monitor high-risk categories and users

For detailed documentation, refer to the project README file."""
        
        # Create a new window for the user guide
        guide_window = tk.Toplevel(self.root)
        guide_window.title("User Guide")
        guide_window.geometry("600x400")
        
        text_widget = ScrolledText(guide_window, wrap=tk.WORD, padx=10, pady=10)
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert(tk.END, guide_text)
        text_widget.config(state=tk.DISABLED)
    
    def on_closing(self):
        """Handle application closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit the application?"):
            if self.db_manager:
                self.db_manager.close_connection()
            self.root.destroy()
    
    def run(self):
        """Start the GUI application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
    
    # Advanced Analytics Methods
    
    def show_ml_fraud_detection(self):
        """Display machine learning-based fraud detection analysis"""
        if not self.advanced_analytics:
            messagebox.showwarning("Analytics Error", "Please connect to database first")
            return
        
        def load_ml_fraud_analysis():
            try:
                self.log_message("Running ML fraud detection analysis...")
                
                fraud_results = self.advanced_analytics.fraud_detection_ml()
                
                self.root.after(0, lambda: self.update_visualization("ML Fraud Detection Analysis", fraud_results, "ml_fraud"))
                
            except Exception as e:
                error_msg = f"Error in ML fraud detection: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_ml_fraud_analysis, daemon=True).start()
    
    def show_customer_segmentation(self):
        """Display customer segmentation analysis"""
        if not self.advanced_analytics:
            messagebox.showwarning("Analytics Error", "Please connect to database first")
            return
        
        def load_segmentation():
            try:
                self.log_message("Running customer segmentation analysis...")
                
                segmentation_results = self.advanced_analytics.customer_segmentation()
                
                self.root.after(0, lambda: self.update_visualization("Customer Segmentation Analysis", segmentation_results, "segmentation"))
                
            except Exception as e:
                error_msg = f"Error in customer segmentation: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_segmentation, daemon=True).start()
    
    def show_predictive_modeling(self):
        """Display predictive modeling analysis"""
        if not self.advanced_analytics:
            messagebox.showwarning("Analytics Error", "Please connect to database first")
            return
        
        # Ask user for target variable
        target_options = ['savings_rate', 'credit_score', 'monthly_income', 'monthly_expense_total']
        
        # Create simple dialog for target selection
        target_window = tk.Toplevel(self.root)
        target_window.title("Select Target Variable")
        target_window.geometry("300x200")
        target_window.transient(self.root)
        target_window.grab_set()
        
        selected_target = tk.StringVar(value='savings_rate')
        
        ttk.Label(target_window, text="Select target variable for prediction:", font=('Arial', 12)).pack(pady=10)
        
        for target in target_options:
            ttk.Radiobutton(target_window, text=target.replace('_', ' ').title(), 
                           variable=selected_target, value=target).pack(pady=5)
        
        def run_prediction():
            target = selected_target.get()
            target_window.destroy()
            
            def load_prediction():
                try:
                    self.log_message(f"Running predictive modeling for {target}...")
                    
                    prediction_results = self.advanced_analytics.predictive_modeling(target=target)
                    
                    self.root.after(0, lambda: self.update_visualization(f"Predictive Modeling: {target}", prediction_results, "prediction"))
                    
                except Exception as e:
                    error_msg = f"Error in predictive modeling: {str(e)}"
                    self.root.after(0, lambda: self.log_message(error_msg))
            
            threading.Thread(target=load_prediction, daemon=True).start()
        
        ttk.Button(target_window, text="Run Analysis", command=run_prediction).pack(pady=20)
        ttk.Button(target_window, text="Cancel", command=target_window.destroy).pack()
    
    def show_correlation_analysis(self):
        """Display correlation analysis"""
        if not self.advanced_analytics:
            messagebox.showwarning("Analytics Error", "Please connect to database first")
            return
        
        def load_correlation():
            try:
                self.log_message("Running correlation analysis...")
                
                correlation_results = self.advanced_analytics.correlation_analysis()
                
                self.root.after(0, lambda: self.update_visualization("Advanced Correlation Analysis", correlation_results, "correlation"))
                
            except Exception as e:
                error_msg = f"Error in correlation analysis: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_correlation, daemon=True).start()
    
    def show_time_series_analysis(self):
        """Display time series analysis"""
        if not self.advanced_analytics:
            messagebox.showwarning("Analytics Error", "Please connect to database first")
            return
        
        # Option to analyze specific user or all users
        user_id = self.selected_user_id.get()
        target_user = None if user_id == 'All' else int(user_id) if user_id.isdigit() else None
        
        def load_time_series():
            try:
                self.log_message("Running time series analysis...")
                
                time_series_results = self.advanced_analytics.time_series_analysis(user_id=target_user)
                
                title = f"Time Series Analysis" + (f" - User {target_user}" if target_user else " - All Users")
                self.root.after(0, lambda: self.update_visualization(title, time_series_results, "time_series"))
                
            except Exception as e:
                error_msg = f"Error in time series analysis: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_time_series, daemon=True).start()
    
    def show_risk_assessment(self):
        """Display comprehensive risk assessment"""
        if not self.advanced_analytics:
            messagebox.showwarning("Analytics Error", "Please connect to database first")
            return
        
        def load_risk_assessment():
            try:
                self.log_message("Running comprehensive risk assessment...")
                
                risk_results = self.advanced_analytics.risk_assessment()
                
                self.root.after(0, lambda: self.update_visualization("Comprehensive Risk Assessment", risk_results, "risk"))
                
            except Exception as e:
                error_msg = f"Error in risk assessment: {str(e)}"
                self.root.after(0, lambda: self.log_message(error_msg))
        
        threading.Thread(target=load_risk_assessment, daemon=True).start()

def main():
    """Main entry point"""
    try:
        app = PersonalFinanceGUI()
        app.run()
    except Exception as e:
        print(f"Application error: {e}")
        messagebox.showerror("Application Error", f"Failed to start application: {e}")

if __name__ == "__main__":
    main()