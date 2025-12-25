"""
Main Entry Point for Temperature Monitoring System
Raspberry Pi + LM35 + MCP3008 + LCD 16x2 Simulation
"""

import tkinter as tk
from gui import TemperatureMonitorGUI


def main():
    """
    Initialize and run the application
    """
    # Create root window
    root = tk.Tk()
    
    # Initialize GUI application
    app = TemperatureMonitorGUI(root)
    
    # Start Tkinter event loop
    root.mainloop()


if __name__ == "__main__":
    main()