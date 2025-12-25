"""
GUI Application for Temperature Monitoring System
Uses Tkinter for interface and integrates all modules
"""

import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import config
from sensor_simulator import SensorSimulator
import data_processor
from display_lcd import format_lcd, format_lcd_centered
from plot_handler import PlotHandler


class TemperatureMonitorGUI:
    """
    Main GUI application for temperature monitoring
    """
    
    def __init__(self, root):
        """
        Initialize GUI application
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title(config.WINDOW_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.configure(bg=config.COLORS['background'])
        
        # Initialize components
        self.sensor = SensorSimulator(mode='auto')
        self.plot_handler = PlotHandler()
        
        # State variables
        self.is_running = False
        self.update_job = None
        
        # Create GUI components
        self.create_widgets()
        
        # Embed matplotlib plot
        self.embed_plot()
        
        # Protocol for window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """
        Create all GUI widgets
        """
        # Main container with padding
        main_frame = tk.Frame(self.root, bg=config.COLORS['background'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top section: Controls
        self.create_control_panel(main_frame)
        
        # Middle section: LCD Display and Data
        self.create_display_panel(main_frame)
        
        # Bottom section: Plot (will be added via embed_plot)
        self.plot_frame = tk.Frame(main_frame, bg=config.COLORS['background'])
        self.plot_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
    
    def create_control_panel(self, parent):
        """
        Create control panel with mode selection and buttons
        """
        control_frame = tk.LabelFrame(
            parent,
            text="Control Panel",
            font=("Arial", 12, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text'],
            padx=10,
            pady=10
        )
        control_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Left side: Mode selection and slider
        left_frame = tk.Frame(control_frame, bg=config.COLORS['panel'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Mode selection
        mode_frame = tk.Frame(left_frame, bg=config.COLORS['panel'])
        mode_frame.pack(side=tk.LEFT, padx=(0, 20))
        
        tk.Label(
            mode_frame,
            text="Mode:",
            font=("Arial", 10, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text']
        ).pack(anchor=tk.W)
        
        self.mode_var = tk.StringVar(value='auto')
        
        auto_radio = tk.Radiobutton(
            mode_frame,
            text="Auto",
            variable=self.mode_var,
            value='auto',
            command=self.on_mode_change,
            font=("Arial", 10),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text'],
            selectcolor=config.COLORS['accent']
        )
        auto_radio.pack(anchor=tk.W)
        
        manual_radio = tk.Radiobutton(
            mode_frame,
            text="Manual",
            variable=self.mode_var,
            value='manual',
            command=self.on_mode_change,
            font=("Arial", 10),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text'],
            selectcolor=config.COLORS['accent']
        )
        manual_radio.pack(anchor=tk.W)
        
        # Manual temperature slider
        slider_frame = tk.Frame(left_frame, bg=config.COLORS['panel'])
        slider_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        tk.Label(
            slider_frame,
            text="Manual Temperature (°C):",
            font=("Arial", 10, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text']
        ).pack(anchor=tk.W)
        
        self.temp_slider = tk.Scale(
            slider_frame,
            from_=0,
            to=100,
            orient=tk.HORIZONTAL,
            length=300,
            font=("Arial", 9),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text'],
            troughcolor=config.COLORS['background'],
            highlightbackground=config.COLORS['panel'],
            command=self.on_slider_change
        )
        self.temp_slider.set(25)
        self.temp_slider.pack(fill=tk.X, pady=(5, 0))
        self.temp_slider.config(state=tk.DISABLED)  # Disabled in auto mode
        
        # Right side: Buttons
        button_frame = tk.Frame(control_frame, bg=config.COLORS['panel'])
        button_frame.pack(side=tk.RIGHT)
        
        self.start_button = tk.Button(
            button_frame,
            text="Start",
            command=self.start_monitoring,
            font=("Arial", 10, "bold"),
            bg='#27AE60',
            fg='white',
            width=8,
            cursor='hand2'
        )
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(
            button_frame,
            text="Stop",
            command=self.stop_monitoring,
            font=("Arial", 10, "bold"),
            bg='#E74C3C',
            fg='white',
            width=8,
            cursor='hand2',
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.reset_button = tk.Button(
            button_frame,
            text="Reset",
            command=self.reset_system,
            font=("Arial", 10, "bold"),
            bg='#3498DB',
            fg='white',
            width=8,
            cursor='hand2'
        )
        self.reset_button.pack(side=tk.LEFT, padx=5)
    
    def create_display_panel(self, parent):
        """
        Create display panel for LCD and sensor data
        """
        display_frame = tk.Frame(parent, bg=config.COLORS['background'])
        display_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Left: LCD Display
        lcd_frame = tk.LabelFrame(
            display_frame,
            text="LCD 16x2 Display",
            font=("Arial", 12, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text'],
            padx=15,
            pady=15
        )
        lcd_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # LCD with monospace font
        lcd_inner = tk.Frame(
            lcd_frame,
            bg=config.COLORS['lcd_bg'],
            relief=tk.SUNKEN,
            borderwidth=3
        )
        lcd_inner.pack()
        
        self.lcd_line1 = tk.Label(
            lcd_inner,
            text="Temperature:    ",
            font=("Courier", 14, "bold"),
            bg=config.COLORS['lcd_bg'],
            fg=config.COLORS['lcd_text'],
            width=16,
            anchor=tk.W
        )
        self.lcd_line1.pack()
        
        self.lcd_line2 = tk.Label(
            lcd_inner,
            text="-- -- C         ",
            font=("Courier", 14, "bold"),
            bg=config.COLORS['lcd_bg'],
            fg=config.COLORS['lcd_text'],
            width=16,
            anchor=tk.W
        )
        self.lcd_line2.pack()
        
        # Right: Sensor Data
        data_frame = tk.LabelFrame(
            display_frame,
            text="Sensor Data",
            font=("Arial", 12, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text'],
            padx=15,
            pady=15
        )
        data_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # ADC Value
        tk.Label(
            data_frame,
            text="ADC Value:",
            font=("Arial", 10, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text']
        ).grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.adc_label = tk.Label(
            data_frame,
            text="---",
            font=("Arial", 10),
            bg=config.COLORS['panel'],
            fg=config.COLORS['accent']
        )
        self.adc_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Voltage
        tk.Label(
            data_frame,
            text="Voltage:",
            font=("Arial", 10, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text']
        ).grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.voltage_label = tk.Label(
            data_frame,
            text="--- V",
            font=("Arial", 10),
            bg=config.COLORS['panel'],
            fg=config.COLORS['accent']
        )
        self.voltage_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Temperature
        tk.Label(
            data_frame,
            text="Temperature:",
            font=("Arial", 10, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text']
        ).grid(row=2, column=0, sticky=tk.W, pady=5)
        
        self.temp_label = tk.Label(
            data_frame,
            text="--- °C",
            font=("Arial", 10),
            bg=config.COLORS['panel'],
            fg=config.COLORS['accent']
        )
        self.temp_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=5)
        
        # Status
        tk.Label(
            data_frame,
            text="Status:",
            font=("Arial", 10, "bold"),
            bg=config.COLORS['panel'],
            fg=config.COLORS['text']
        ).grid(row=3, column=0, sticky=tk.W, pady=5)
        
        self.status_label = tk.Label(
            data_frame,
            text="Stopped",
            font=("Arial", 10),
            bg=config.COLORS['panel'],
            fg='#E74C3C'
        )
        self.status_label.grid(row=3, column=1, sticky=tk.W, padx=(10, 0), pady=5)
    
    def embed_plot(self):
        """
        Embed matplotlib plot into Tkinter window
        """
        # Create canvas for matplotlib figure
        self.canvas = FigureCanvasTkAgg(self.plot_handler.fig, master=self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def on_mode_change(self):
        """
        Handle mode change between auto and manual
        """
        mode = self.mode_var.get()
        self.sensor.set_mode(mode)
        
        if mode == 'manual':
            self.temp_slider.config(state=tk.NORMAL)
        else:
            self.temp_slider.config(state=tk.DISABLED)
    
    def on_slider_change(self, value):
        """
        Handle manual temperature slider change
        """
        temp = float(value)
        self.sensor.set_manual_temperature(temp)
    
    def start_monitoring(self):
        """
        Start temperature monitoring
        """
        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.status_label.config(text="Running", fg='#27AE60')
        
        # Start update loop
        self.update_data()
    
    def stop_monitoring(self):
        """
        Stop temperature monitoring
        """
        self.is_running = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="Stopped", fg='#E74C3C')
        
        # Cancel scheduled update
        if self.update_job:
            self.root.after_cancel(self.update_job)
            self.update_job = None
    
    def reset_system(self):
        """
        Reset all data and displays
        """
        # Stop if running
        if self.is_running:
            self.stop_monitoring()
        
        # Reset sensor
        self.sensor.reset()
        
        # Reset plot
        self.plot_handler.reset_plot()
        self.canvas.draw()
        
        # Reset displays
        self.lcd_line2.config(text="-- -- C         ")
        self.adc_label.config(text="---")
        self.voltage_label.config(text="--- V")
        self.temp_label.config(text="--- °C")
        
        # Reset slider
        self.temp_slider.set(25)
    
    def update_data(self):
        """
        Update all displays with new sensor data
        Called every UPDATE_INTERVAL seconds
        """
        if not self.is_running:
            return
        
        # Get ADC value from sensor
        adc_value = self.sensor.get_adc_value()
        
        # Convert to voltage and temperature
        voltage = data_processor.adc_to_voltage(adc_value)
        temperature = data_processor.voltage_to_temperature(voltage)
        
        # Update LCD display
        line1, line2 = format_lcd(temperature)
        self.lcd_line1.config(text=line1)
        self.lcd_line2.config(text=line2)
        
        # Update sensor data labels
        self.adc_label.config(text=f"{adc_value}")
        self.voltage_label.config(text=f"{voltage:.3f} V")
        self.temp_label.config(text=f"{temperature:.2f} °C")
        
        # Update plot
        self.plot_handler.update_plot(temperature)
        self.canvas.draw()
        
        # Schedule next update
        update_interval_ms = int(config.UPDATE_INTERVAL * 1000)
        self.update_job = self.root.after(update_interval_ms, self.update_data)
    
    def on_closing(self):
        """
        Handle window close event
        """
        self.stop_monitoring()
        self.plot_handler.close()
        self.root.destroy()


def main():
    """
    Main entry point
    """
    root = tk.Tk()
    app = TemperatureMonitorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()