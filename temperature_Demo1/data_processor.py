"""
Data Processor Module
Converts ADC values to voltage and temperature
"""

import config


def validate_adc(adc):
    """
    Validate ADC value is within valid range
    
    Args:
        adc (int): ADC value to validate
        
    Returns:
        bool: True if valid
        
    Raises:
        ValueError: If ADC is out of range
    """
    if not isinstance(adc, (int, float)):
        raise TypeError(f"ADC must be numeric, got {type(adc)}")
    
    if adc < 0 or adc > config.ADC_MAX_VALUE:
        raise ValueError(
            f"ADC value {adc} is out of range (0-{config.ADC_MAX_VALUE})"
        )
    
    return True


def validate_voltage(voltage):
    """
    Validate voltage is within reasonable range
    
    Args:
        voltage (float): Voltage to validate
        
    Returns:
        bool: True if valid
        
    Raises:
        ValueError: If voltage is out of range
    """
    if not isinstance(voltage, (int, float)):
        raise TypeError(f"Voltage must be numeric, got {type(voltage)}")
    
    if voltage < 0 or voltage > config.VREF:
        raise ValueError(
            f"Voltage {voltage}V is out of range (0-{config.VREF}V)"
        )
    
    return True


def validate_temperature(temperature):
    """
    Validate temperature is within LM35 operating range
    
    Args:
        temperature (float): Temperature in Celsius
        
    Returns:
        bool: True if valid, False if out of range (warning only)
    """
    if not isinstance(temperature, (int, float)):
        raise TypeError(f"Temperature must be numeric, got {type(temperature)}")
    
    # LM35 can measure from -55°C to 150°C
    if temperature < config.TEMP_MIN or temperature > config.TEMP_MAX:
        return False  # Out of range but not fatal
    
    return True


def adc_to_voltage(adc):
    """
    Convert ADC value to voltage
    
    Formula: voltage = (adc * VREF) / ADC_RESOLUTION
    
    Args:
        adc (int): ADC value (0-1023)
        
    Returns:
        float: Voltage in volts (V)
        
    Raises:
        ValueError: If ADC is out of valid range
    """
    validate_adc(adc)
    
    voltage = (adc * config.VREF) / config.ADC_RESOLUTION
    
    return voltage


def voltage_to_temperature(voltage):
    """
    Convert voltage to temperature using LM35 scale
    
    LM35 outputs 10mV per degree Celsius
    Formula: temperature = voltage * 100
    (since 10mV/°C = 0.01V/°C → 1V = 100°C)
    
    Args:
        voltage (float): Voltage in volts (V)
        
    Returns:
        float: Temperature in Celsius (°C)
        
    Raises:
        ValueError: If voltage is out of valid range
    """
    validate_voltage(voltage)
    
    temperature = voltage * config.LM35_SCALE
    
    # Check if temperature is within sensor range
    if not validate_temperature(temperature):
        print(f"Warning: Temperature {temperature:.2f}°C is out of LM35 range "
              f"({config.TEMP_MIN}°C to {config.TEMP_MAX}°C)")
    
    return temperature


def adc_to_temperature(adc):
    """
    Direct conversion from ADC to temperature
    Combines adc_to_voltage and voltage_to_temperature
    
    Formula: temperature = (adc * VREF / ADC_RESOLUTION) * LM35_SCALE
    Simplified: temperature = adc * (VREF * LM35_SCALE) / ADC_RESOLUTION
    
    Args:
        adc (int): ADC value (0-1023)
        
    Returns:
        float: Temperature in Celsius (°C)
        
    Raises:
        ValueError: If ADC is out of valid range
    """
    validate_adc(adc)
    
    # Direct calculation for efficiency
    temperature = adc * (config.VREF * config.LM35_SCALE) / config.ADC_RESOLUTION
    
    # Check if temperature is within sensor range
    if not validate_temperature(temperature):
        print(f"Warning: Temperature {temperature:.2f}°C is out of LM35 range "
              f"({config.TEMP_MIN}°C to {config.TEMP_MAX}°C)")
    
    return temperature


def get_conversion_info(adc):
    """
    Get detailed conversion information for debugging
    
    Args:
        adc (int): ADC value
        
    Returns:
        dict: Dictionary containing all conversion steps
    """
    voltage = adc_to_voltage(adc)
    temperature = voltage_to_temperature(voltage)
    in_range = validate_temperature(temperature)
    
    return {
        'adc': adc,
        'voltage': voltage,
        'temperature': temperature,
        'in_range': in_range,
        'unit': '°C'
    }


# Example usage and testing
if __name__ == "__main__":
    print("Testing Data Processor...")
    print("=" * 60)
    
    # Test 1: Normal conversions
    print("\n1. Normal Conversion Tests:")
    test_adc_values = [0, 256, 512, 775, 1023]
    
    for adc in test_adc_values:
        voltage = adc_to_voltage(adc)
        temp = voltage_to_temperature(voltage)
        temp_direct = adc_to_temperature(adc)
        
        print(f"  ADC: {adc:4d} → Voltage: {voltage:.3f}V → Temp: {temp:.2f}°C "
              f"(Direct: {temp_direct:.2f}°C)")
    
    # Test 2: Detailed conversion info
    print("\n2. Detailed Conversion Info:")
    info = get_conversion_info(775)
    print(f"  ADC: {info['adc']}")
    print(f"  Voltage: {info['voltage']:.3f}V")
    print(f"  Temperature: {info['temperature']:.2f}{info['unit']}")
    print(f"  In Range: {info['in_range']}")
    
    # Test 3: Edge cases
    print("\n3. Edge Case Tests:")
    edge_cases = [
        (0, "Minimum ADC (0°C)"),
        (1023, "Maximum ADC (~322°C - out of range)"),
        (512, "Mid-range (~165°C)"),
    ]
    
    for adc, description in edge_cases:
        try:
            temp = adc_to_temperature(adc)
            print(f"  {description}: {temp:.2f}°C")
        except ValueError as e:
            print(f"  {description}: Error - {e}")
    
    # Test 4: Error handling
    print("\n4. Error Handling Tests:")
    
    # Invalid ADC
    try:
        adc_to_voltage(1500)
    except ValueError as e:
        print(f"  ✓ Caught invalid ADC: {e}")
    
    # Invalid voltage
    try:
        voltage_to_temperature(5.0)
    except ValueError as e:
        print(f"  ✓ Caught invalid voltage: {e}")
    
    # Invalid type
    try:
        adc_to_voltage("invalid")
    except TypeError as e:
        print(f"  ✓ Caught invalid type: {e}")
    
    # Test 5: Practical examples
    print("\n5. Practical Temperature Examples:")
    practical_temps = [
        ("Room temperature", 25),
        ("Body temperature", 37),
        ("Boiling water", 100),
        ("Freezing point", 0),
    ]
    
    for name, temp in practical_temps:
        # Reverse calculation: temp → voltage → ADC
        voltage = temp / config.LM35_SCALE
        adc = int((voltage / config.VREF) * config.ADC_RESOLUTION)
        
        # Forward calculation to verify
        calculated_temp = adc_to_temperature(adc)
        
        print(f"  {name:20s}: {temp}°C → ADC {adc:4d} → {calculated_temp:.2f}°C")
    
    print("\n✓ All tests completed!")