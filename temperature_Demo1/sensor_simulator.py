"""
Sensor Simulator Module
Simulates LM35 temperature sensor connected to MCP3008 ADC
"""

import random
import time
import config


class SensorSimulator:
    """
    Simulates MCP3008 ADC output based on LM35 temperature sensor
    
    Modes:
    - 'auto': Temperature varies randomly within limits
    - 'manual': Temperature is set manually by user
    """
    
    def __init__(self, mode='auto', initial_temp=None):
        """
        Initialize the sensor simulator
        
        Args:
            mode (str): 'auto' or 'manual'
            initial_temp (float): Initial temperature in Celsius (optional)
        """
        self.mode = mode
        self.manual_temperature = initial_temp or config.AUTO_INITIAL_TEMP
        self.current_temperature = self.manual_temperature
        self.last_update_time = time.time()
        
        # Validate initial temperature
        self._validate_temperature(self.current_temperature)
    
    def _validate_temperature(self, temp):
        """
        Validate temperature is within LM35 operating range
        
        Args:
            temp (float): Temperature in Celsius
            
        Raises:
            ValueError: If temperature is out of range
        """
        if temp < config.TEMP_MIN or temp > config.TEMP_MAX:
            raise ValueError(
                f"Temperature {temp}°C is out of range "
                f"({config.TEMP_MIN}°C to {config.TEMP_MAX}°C)"
            )
    
    def _temperature_to_adc(self, temp):
        """
        Convert temperature to ADC value
        
        Formula:
        1. Voltage = temp / LM35_SCALE (temp / 100)
        2. ADC = (Voltage / VREF) * ADC_RESOLUTION
        3. Combined: ADC = (temp / 100) * (1024 / 3.3)
        
        Args:
            temp (float): Temperature in Celsius
            
        Returns:
            int: ADC value (0-1023)
        """
        voltage = temp / config.LM35_SCALE
        adc_value = (voltage / config.VREF) * config.ADC_RESOLUTION
        
        # Clamp to valid ADC range
        adc_value = max(0, min(config.ADC_MAX_VALUE, int(adc_value)))
        
        return adc_value
    
    def _update_auto_temperature(self):
        """
        Update temperature in auto mode with random variation
        Simulates realistic temperature drift over time
        """
        current_time = time.time()
        elapsed = current_time - self.last_update_time
        
        # Only update if enough time has passed
        if elapsed >= config.UPDATE_INTERVAL:
            # Random variation: ±AUTO_TEMP_VARIATION degrees
            variation = random.uniform(
                -config.AUTO_TEMP_VARIATION,
                config.AUTO_TEMP_VARIATION
            )
            
            # Apply variation to current temperature
            new_temp = self.current_temperature + variation
            
            # Clamp to valid range
            new_temp = max(config.TEMP_MIN, min(config.TEMP_MAX, new_temp))
            
            self.current_temperature = new_temp
            self.last_update_time = current_time
    
    def get_adc_value(self):
        """
        Get current ADC value based on temperature and mode
        
        Returns:
            int: ADC value (0-1023)
        """
        if self.mode == 'auto':
            self._update_auto_temperature()
        else:  # manual mode
            self.current_temperature = self.manual_temperature
        
        return self._temperature_to_adc(self.current_temperature)
    
    def get_current_temperature(self):
        """
        Get current temperature (for debugging/display)
        
        Returns:
            float: Current temperature in Celsius
        """
        return self.current_temperature
    
    def set_manual_temperature(self, temp):
        """
        Set temperature for manual mode
        
        Args:
            temp (float): Desired temperature in Celsius
            
        Raises:
            ValueError: If temperature is out of valid range
        """
        self._validate_temperature(temp)
        self.manual_temperature = temp
        
        # If in manual mode, update immediately
        if self.mode == 'manual':
            self.current_temperature = temp
    
    def set_mode(self, mode):
        """
        Set simulation mode
        
        Args:
            mode (str): 'auto' or 'manual'
            
        Raises:
            ValueError: If mode is invalid
        """
        if mode not in ['auto', 'manual']:
            raise ValueError(f"Invalid mode: {mode}. Must be 'auto' or 'manual'")
        
        self.mode = mode
        self.last_update_time = time.time()
        
        # Reset to manual temperature when switching to manual
        if mode == 'manual':
            self.current_temperature = self.manual_temperature
    
    def get_mode(self):
        """
        Get current simulation mode
        
        Returns:
            str: Current mode ('auto' or 'manual')
        """
        return self.mode
    
    def reset(self):
        """
        Reset simulator to initial state
        """
        self.current_temperature = config.AUTO_INITIAL_TEMP
        self.manual_temperature = config.AUTO_INITIAL_TEMP
        self.last_update_time = time.time()


# Example usage and testing
if __name__ == "__main__":
    print("Testing SensorSimulator...")
    print("=" * 50)
    
    # Test auto mode
    print("\n1. Auto Mode Test:")
    sensor = SensorSimulator(mode='auto')
    for i in range(5):
        adc = sensor.get_adc_value()
        temp = sensor.get_current_temperature()
        print(f"  Reading {i+1}: Temp = {temp:.2f}°C, ADC = {adc}")
        time.sleep(1)
    
    # Test manual mode
    print("\n2. Manual Mode Test:")
    sensor.set_mode('manual')
    test_temps = [0, 25, 50, 100]
    for temp in test_temps:
        sensor.set_manual_temperature(temp)
        adc = sensor.get_adc_value()
        print(f"  Set {temp}°C → ADC = {adc}")
    
    # Test edge cases
    print("\n3. Edge Case Test:")
    try:
        sensor.set_manual_temperature(200)  # Out of range
    except ValueError as e:
        print(f"  ✓ Caught error: {e}")
    
    print("\n4. Mode switching:")
    print(f"  Current mode: {sensor.get_mode()}")
    sensor.set_mode('auto')
    print(f"  Switched to: {sensor.get_mode()}")
    
    print("\n✓ All tests completed!")