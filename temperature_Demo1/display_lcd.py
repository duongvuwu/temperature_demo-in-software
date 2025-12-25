"""
LCD Display Module
Simulates 16x2 character LCD display formatting
"""

import config


def format_lcd(temp):
    """
    Format temperature for 16x2 LCD display
    
    Line 1: "Temperature:"
    Line 2: "XX.XX C" (centered or left-aligned)
    
    Args:
        temp (float): Temperature in Celsius
        
    Returns:
        tuple: (line1, line2) - Two strings, each max 16 characters
    """
    # Line 1: Static label
    line1 = "Temperature:"
    
    # Line 2: Format temperature with 2 decimal places
    temp_str = f"{temp:.2f} C"
    line2 = temp_str
    
    # Ensure lines don't exceed LCD width
    line1 = line1[:config.LCD_COLS]
    line2 = line2[:config.LCD_COLS]
    
    # Pad lines to exactly 16 characters (optional, for visual consistency)
    line1 = line1.ljust(config.LCD_COLS)
    line2 = line2.ljust(config.LCD_COLS)
    
    return (line1, line2)


def format_lcd_centered(temp):
    """
    Format temperature for 16x2 LCD with centered text
    
    Args:
        temp (float): Temperature in Celsius
        
    Returns:
        tuple: (line1, line2) - Two strings, centered, each 16 characters
    """
    # Line 1: Static label
    line1 = "Temperature:"
    
    # Line 2: Format temperature
    temp_str = f"{temp:.2f} C"
    
    # Center both lines
    line1 = line1.center(config.LCD_COLS)
    line2 = temp_str.center(config.LCD_COLS)
    
    return (line1, line2)


def format_lcd_custom(label, value, unit="C"):
    """
    Format custom label and value for 16x2 LCD
    
    Args:
        label (str): Label text for line 1
        value (float): Numeric value to display
        unit (str): Unit of measurement (default: "C")
        
    Returns:
        tuple: (line1, line2) - Two strings, each max 16 characters
    """
    # Line 1: Custom label
    line1 = label[:config.LCD_COLS].ljust(config.LCD_COLS)
    
    # Line 2: Value with unit
    value_str = f"{value:.2f} {unit}"
    line2 = value_str[:config.LCD_COLS].ljust(config.LCD_COLS)
    
    return (line1, line2)


def print_lcd(line1, line2, border=True):
    """
    Print LCD display to console with visual border
    
    Args:
        line1 (str): First line of LCD
        line2 (str): Second line of LCD
        border (bool): Whether to draw border around LCD
    """
    if border:
        print("┌" + "─" * config.LCD_COLS + "┐")
        print("│" + line1 + "│")
        print("│" + line2 + "│")
        print("└" + "─" * config.LCD_COLS + "┘")
    else:
        print(line1)
        print(line2)


def get_lcd_display_string(line1, line2, border=True):
    """
    Get LCD display as a single formatted string
    
    Args:
        line1 (str): First line of LCD
        line2 (str): Second line of LCD
        border (bool): Whether to include border
        
    Returns:
        str: Complete LCD display as string
    """
    if border:
        display = "┌" + "─" * config.LCD_COLS + "┐\n"
        display += "│" + line1 + "│\n"
        display += "│" + line2 + "│\n"
        display += "└" + "─" * config.LCD_COLS + "┘"
    else:
        display = line1 + "\n" + line2
    
    return display


def validate_lcd_line(line):
    """
    Validate that a line fits within LCD constraints
    
    Args:
        line (str): Line to validate
        
    Returns:
        bool: True if valid
        
    Raises:
        ValueError: If line is too long
    """
    if len(line) > config.LCD_COLS:
        raise ValueError(
            f"Line '{line}' is {len(line)} characters, "
            f"exceeds LCD width of {config.LCD_COLS}"
        )
    return True


# Example usage and testing
if __name__ == "__main__":
    print("Testing LCD Display Formatter...")
    print("=" * 60)
    
    # Test 1: Basic formatting
    print("\n1. Basic Format Test:")
    temperatures = [0.00, 25.50, 37.00, 100.00, -10.50]
    
    for temp in temperatures:
        line1, line2 = format_lcd(temp)
        print(f"\nTemperature: {temp}°C")
        print_lcd(line1, line2)
    
    # Test 2: Centered formatting
    print("\n2. Centered Format Test:")
    temp = 25.75
    line1, line2 = format_lcd_centered(temp)
    print(f"\nTemperature: {temp}°C (Centered)")
    print_lcd(line1, line2)
    
    # Test 3: Custom formatting
    print("\n3. Custom Format Test:")
    line1, line2 = format_lcd_custom("Humidity:", 65.5, "%")
    print("\nCustom display:")
    print_lcd(line1, line2)
    
    line1, line2 = format_lcd_custom("Pressure:", 1013.25, "hPa")
    print("\nCustom display:")
    print_lcd(line1, line2)
    
    # Test 4: Edge cases
    print("\n4. Edge Case Tests:")
    
    # Very long temperature value
    extreme_temp = 999.99
    line1, line2 = format_lcd(extreme_temp)
    print(f"\nExtreme temperature: {extreme_temp}°C")
    print_lcd(line1, line2)
    
    # Negative temperature
    negative_temp = -55.00
    line1, line2 = format_lcd(negative_temp)
    print(f"\nNegative temperature: {negative_temp}°C")
    print_lcd(line1, line2)
    
    # Test 5: String output without border
    print("\n5. String Output Test:")
    line1, line2 = format_lcd(25.50)
    display_str = get_lcd_display_string(line1, line2, border=False)
    print("\nWithout border:")
    print(display_str)
    
    # Test 6: Line length validation
    print("\n6. Validation Test:")
    try:
        validate_lcd_line("This is a very long line that exceeds 16 characters")
    except ValueError as e:
        print(f"  ✓ Caught validation error: {e}")
    
    # Test 7: Character width demonstration
    print("\n7. Character Width Verification:")
    line1, line2 = format_lcd(25.5)
    print(f"Line 1 length: {len(line1)} chars (max: {config.LCD_COLS})")
    print(f"Line 2 length: {len(line2)} chars (max: {config.LCD_COLS})")
    print(f"Line 1: '{line1}'")
    print(f"Line 2: '{line2}'")
    
    # Test 8: Comparison of formats
    print("\n8. Format Comparison:")
    temp = 42.75
    
    print("\nLeft-aligned (default):")
    line1, line2 = format_lcd(temp)
    print_lcd(line1, line2)
    
    print("\nCentered:")
    line1, line2 = format_lcd_centered(temp)
    print_lcd(line1, line2)
    
    print("\n✓ All tests completed!")