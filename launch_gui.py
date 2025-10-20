"""
Tekil Temel GUI Launcher
Simple launcher with error handling
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

def check_dependencies():
    """Check if all required modules are available"""
    try:
        import tkinter
        import math
        return True
    except ImportError as e:
        messagebox.showerror("Dependency Error", 
                           f"Required module not found: {e}\n\n"
                           "Please ensure Python with tkinter is properly installed.")
        return False

def main():
    """Main launcher function"""
    try:
        # Check dependencies
        if not check_dependencies():
            return
        
        # Import and run the GUI
        from temel_gui import TemelGUI
        
        app = TemelGUI()
        app.run()
        
    except ImportError:
        # If temel_gui import fails, show error
        root = tk.Tk()
        root.withdraw()  # Hide main window
        
        messagebox.showerror("Import Error", 
                           "Could not import temel_gui module.\n\n"
                           "Please ensure temel_gui.py is in the same directory.")
        
    except Exception as e:
        # Handle any other errors
        root = tk.Tk()
        root.withdraw()  # Hide main window
        
        messagebox.showerror("Unexpected Error", 
                           f"An unexpected error occurred:\n\n{str(e)}\n\n"
                           "Please check the console for more details.")
        print(f"Error details: {e}")
        
if __name__ == "__main__":
    main()