"""
Configuration file for Temperature Monitoring Simulation System
LM35 → MCP3008 → Raspberry Pi → LCD 16x2
"""

# ADC Configuration (MCP3008)
VREF = 3.3              # Reference voltage for MCP3008 (Volts)
ADC_RESOLUTION = 1024   # 10-bit ADC resolution (2^10)
ADC_MAX_VALUE = 1023    # Maximum ADC output value (0-1023)

# Sensor Configuration (LM35)
LM35_SCALE = 100        # LM35 scale factor: 10mV/°C → 100°C/V
TEMP_MIN = -55          # LM35 minimum operating temperature (°C)
TEMP_MAX = 150          # LM35 maximum operating temperature (°C)

# System Timing
UPDATE_INTERVAL = 1.0   # Data update interval (seconds)

# LCD Display Configuration (16x2)=
LCD_COLS = 16           # Number of columns
LCD_ROWS = 2            # Number of rows
LCD_I2C_ADDRESS = 0x27  # Default I2C address for PCF8574

# GUI Configuration (Optional for simulation)
WINDOW_WIDTH = 800      # GUI window width (pixels)
WINDOW_HEIGHT = 600     # GUI window height (pixels)
WINDOW_TITLE = "Temperature Monitoring System - Raspberry Pi"

# Color scheme (Hex colors)
COLORS = {
    'background': '#2C3E50',        # Dark blue-gray
    'panel': '#34495E',              # Lighter gray
    'lcd_bg': '#1E4D2B',             # Dark green LCD background
    'lcd_text': '#7FFF00',           # Chartreuse LCD text
    'text': '#ECF0F1',               # Light gray text
    'accent': '#3498DB',             # Bright blue accent
    'chart_line': '#E74C3C',         # Red chart line
    'grid': '#7F8C8D'                # Medium gray grid
}

# Simulation Mode
SIMULATION_MODE = {
    'auto': True,           # Auto mode: random temperature variation
    'manual': False         # Manual mode: user-controlled temperature
}

# Auto mode parameters
AUTO_TEMP_VARIATION = 2.0   # Maximum temperature change per update (°C)
AUTO_INITIAL_TEMP = 25.0    # Initial temperature in auto mode (°C)

# Data History
MAX_HISTORY_POINTS = 60     # Maximum number of data points to store (60 seconds)

# Conversion Functions (as constants for validation)
# Temperature to ADC: ADC = (Temp / 100) * (ADC_RESOLUTION / VREF)
# ADC to Voltage: V = (ADC * VREF) / ADC_RESOLUTION
# Voltage to Temperature: Temp = V * LM35_SCALE

def validate_config():
    """
    Validate configuration parameters
    Returns True if all parameters are valid
    """
    assert VREF > 0, "VREF must be positive"
    assert ADC_RESOLUTION > 0, "ADC_RESOLUTION must be positive"
    assert LM35_SCALE > 0, "LM35_SCALE must be positive"
    assert UPDATE_INTERVAL > 0, "UPDATE_INTERVAL must be positive"
    assert TEMP_MIN < TEMP_MAX, "TEMP_MIN must be less than TEMP_MAX"
    assert LCD_COLS > 0 and LCD_ROWS > 0, "LCD dimensions must be positive"
    assert MAX_HISTORY_POINTS > 0, "MAX_HISTORY_POINTS must be positive"
    return True

# Auto-validate on import
if __name__ != "__main__":
    validate_config()