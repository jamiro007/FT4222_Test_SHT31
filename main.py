#!/usr/bin/env python3
"""
SHT31 Temperature and Humidity Sensor Reader
Main application to read data from SHT31 sensor using FT4222 USB-to-I2C adapter.
"""

import sys
import time
from ft4222_i2c import FT4222I2C
from sht31 import SHT31

def main():
    """Main application entry point"""
    print("=" * 50)
    print("SHT31 Sensor Data Reader")
    print("=" * 50)
    print()
    
    i2c = None
    sensor = None
    
    try:
        # Initialize FT4222 I2C interface
        i2c = FT4222I2C(vid=0x0403, pid=0x601c)
        i2c.open_device(kbps=100)
        
        # Initialize SHT31 sensor
        sensor = SHT31(i2c, address=SHT31.DEFAULT_ADDRESS)
        
        # Perform soft reset
        print("Performing sensor reset...")
        sensor.soft_reset()
        
        # Read serial number
        print("Reading sensor serial number...")
        serial_number = sensor.read_serial_number()
        print(f"Sensor Serial Number: {serial_number:08X}")
        
        # Check if serial number is valid (not all zeros)
        if serial_number == 0:
            print()
            print("WARNING: Invalid serial number (all zeros)")
            print("This suggests a wiring or power issue")
            print("Check:")
            print("  • Sensor is powered (3.3V ±0.3V)")
            print("  • SDA/SCL wires not swapped")
            print("  • GND connected")
            print("  • Pull-up resistors (4.7kΩ)")
            print()
            
        print()
        
        # Read measurements
        print("Reading sensor data...")
        print("Press Ctrl+C to stop")
        print()
        print(f"{'Time':<10} {'Temperature (°C)':<15} {'Humidity (%)':<15}")
        print("-" * 45)
        
        while True:
            temperature, humidity = sensor.read_measurement(high_repeatability=True)
            timestamp = time.strftime("%H:%M:%S")
            
            print(f"{timestamp:<10} {temperature:<15.2f} {humidity:<15.2f}")
            
            time.sleep(2)  # Read every 2 seconds
            
    except KeyboardInterrupt:
        print()
        print("Measurement stopped by user")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        print()
        print("Possible causes:")
        print("1. FT4222 device not connected or accessible")
        print("2. SHT31 sensor not wired correctly")
        print("3. Sensor not powered (needs 2.4V - 5.5V)")
        print("4. Incorrect I2C address")
        print()
        print("Run diagnostics for more information:")
        print("  python3 test_raw_sht31.py  - Raw data check")
        print("  python3 test_timing_sht31.py - Timing test")
        
        sys.exit(1)
        
    finally:
        if sensor is not None and i2c is not None and i2c.is_open:
            i2c.close_device()
            
    print()
    print("Program completed")

if __name__ == "__main__":
    main()
