"""
Plot Handler Module
Real-time temperature plotting using matplotlib
"""

import matplotlib.pyplot as plt
from collections import deque
import config


class PlotHandler:
    """
    Handles real-time temperature plotting with rolling window
    Stores maximum of MAX_HISTORY_POINTS (60) data points
    """
    
    def __init__(self, max_points=None):
        """
        Initialize plot handler
        
        Args:
            max_points (int): Maximum number of points to store (default from config)
        """
        self.max_points = max_points or config.MAX_HISTORY_POINTS
        
        # Use deque for efficient rolling window
        self.timestamps = deque(maxlen=self.max_points)
        self.temperatures = deque(maxlen=self.max_points)
        
        # Current time counter (in seconds)
        self.current_time = 0
        
        # Matplotlib figure and axis
        self.fig = None
        self.ax = None
        self.line = None
        
        # Plot styling
        self.setup_plot()
    
    def setup_plot(self):
        """
        Setup matplotlib figure and styling
        """
        # Create figure and axis
        self.fig, self.ax = plt.subplots(figsize=(10, 6))
        
        # Initialize empty line
        self.line, = self.ax.plot([], [], 
                                   color=config.COLORS['chart_line'],
                                   linewidth=2,
                                   marker='o',
                                   markersize=4,
                                   label='Temperature')
        
        # Set labels and title
        self.ax.set_xlabel('Time (seconds)', fontsize=12, fontweight='bold')
        self.ax.set_ylabel('Temperature (°C)', fontsize=12, fontweight='bold')
        self.ax.set_title('Real-time Temperature Monitor', 
                         fontsize=14, 
                         fontweight='bold',
                         pad=20)
        
        # Set grid
        self.ax.grid(True, 
                    linestyle='--', 
                    alpha=0.6,
                    color=config.COLORS['grid'])
        
        # Set y-axis limits based on typical temperature range
        self.ax.set_ylim(0, 100)
        
        # Add legend
        self.ax.legend(loc='upper right')
        
        # Tight layout
        plt.tight_layout()
        
        # Interactive mode
        plt.ion()
    
    def update_plot(self, temp):
        """
        Add new temperature data point and update plot
        
        Args:
            temp (float): Temperature in Celsius
        """
        # Add new data point
        self.timestamps.append(self.current_time)
        self.temperatures.append(temp)
        
        # Increment time
        self.current_time += config.UPDATE_INTERVAL
        
        # Update plot data
        self.line.set_data(list(self.timestamps), list(self.temperatures))
        
        # Auto-adjust x-axis limits
        if len(self.timestamps) > 0:
            self.ax.set_xlim(
                max(0, self.timestamps[0] - 1),
                self.timestamps[-1] + 1
            )
        
        # Auto-adjust y-axis limits with some padding
        if len(self.temperatures) > 0:
            temp_min = min(self.temperatures)
            temp_max = max(self.temperatures)
            padding = (temp_max - temp_min) * 0.1 + 5
            
            self.ax.set_ylim(
                max(0, temp_min - padding),
                temp_max + padding
            )
        
        # Redraw canvas
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()
    
    def reset_plot(self):
        """
        Clear all data and reset plot
        """
        # Clear data
        self.timestamps.clear()
        self.temperatures.clear()
        
        # Reset time counter
        self.current_time = 0
        
        # Clear line data
        self.line.set_data([], [])
        
        # Reset axis limits
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 100)
        
        # Redraw
        self.fig.canvas.draw()
        self.fig.canvas.flush_events()
    
    def get_statistics(self):
        """
        Get statistical information about current data
        
        Returns:
            dict: Statistics including min, max, avg, current temperature
        """
        if len(self.temperatures) == 0:
            return {
                'count': 0,
                'min': None,
                'max': None,
                'avg': None,
                'current': None
            }
        
        temps = list(self.temperatures)
        
        return {
            'count': len(temps),
            'min': min(temps),
            'max': max(temps),
            'avg': sum(temps) / len(temps),
            'current': temps[-1]
        }
    
    def save_plot(self, filename='temperature_plot.png'):
        """
        Save current plot to file
        
        Args:
            filename (str): Output filename
        """
        self.fig.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"Plot saved to {filename}")
    
    def close(self):
        """
        Close plot window and cleanup
        """
        plt.close(self.fig)


# Standalone plotting functions (without class)
def create_simple_plot(timestamps, temperatures, title="Temperature Monitor"):
    """
    Create a simple static plot from data arrays
    
    Args:
        timestamps (list): Time values
        temperatures (list): Temperature values
        title (str): Plot title
        
    Returns:
        tuple: (fig, ax) matplotlib objects
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.plot(timestamps, temperatures,
            color=config.COLORS['chart_line'],
            linewidth=2,
            marker='o',
            markersize=4,
            label='Temperature')
    
    ax.set_xlabel('Time (seconds)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Temperature (°C)', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend(loc='upper right')
    
    plt.tight_layout()
    
    return fig, ax


# Example usage and testing
if __name__ == "__main__":
    import time
    import random
    
    print("Testing PlotHandler...")
    print("=" * 60)
    
    # Test 1: Basic plot update
    print("\n1. Real-time Plot Test (10 seconds):")
    print("   Generating random temperature data...")
    
    plot = PlotHandler(max_points=20)  # Smaller window for testing
    
    # Simulate temperature readings
    base_temp = 25.0
    for i in range(20):
        # Random walk temperature
        base_temp += random.uniform(-2, 2)
        base_temp = max(15, min(35, base_temp))  # Clamp to reasonable range
        
        plot.update_plot(base_temp)
        print(f"   Time: {i}s, Temp: {base_temp:.2f}°C")
        
        plt.pause(0.5)  # Half second delay for visibility
    
    # Test 2: Statistics
    print("\n2. Statistics Test:")
    stats = plot.get_statistics()
    print(f"   Data points: {stats['count']}")
    print(f"   Min temp: {stats['min']:.2f}°C")
    print(f"   Max temp: {stats['max']:.2f}°C")
    print(f"   Avg temp: {stats['avg']:.2f}°C")
    print(f"   Current temp: {stats['current']:.2f}°C")
    
    # Test 3: Save plot
    print("\n3. Save Plot Test:")
    plot.save_plot('test_temperature_plot.png')
    
    # Test 4: Reset
    print("\n4. Reset Test:")
    print("   Resetting plot in 2 seconds...")
    time.sleep(2)
    plot.reset_plot()
    print("   ✓ Plot reset complete")
    
    # Add a few more points after reset
    print("\n5. Post-Reset Update Test:")
    for i in range(5):
        temp = 20 + i * 2
        plot.update_plot(temp)
        print(f"   Added point: {temp}°C")
        plt.pause(0.3)
    
    # Test 6: Simple static plot
    print("\n6. Static Plot Test:")
    test_times = list(range(10))
    test_temps = [20 + i + random.uniform(-1, 1) for i in range(10)]
    
    fig, ax = create_simple_plot(test_times, test_temps, "Static Test Plot")
    plt.savefig('test_static_plot.png', dpi=150, bbox_inches='tight')
    print("   ✓ Static plot saved to test_static_plot.png")
    
    # Test 7: Rolling window behavior
    print("\n7. Rolling Window Test (exceeding max points):")
    plot2 = PlotHandler(max_points=10)
    
    for i in range(15):  # Add more than max_points
        plot2.update_plot(25 + i)
    
    stats2 = plot2.get_statistics()
    print(f"   Added 15 points, stored: {stats2['count']} (max: 10)")
    print(f"   ✓ Rolling window working correctly")
    
    print("\n✓ All tests completed!")
    print("\nClose the plot windows to exit...")
    
    plt.show()