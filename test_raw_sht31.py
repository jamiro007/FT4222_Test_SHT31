#!/usr/bin/env python3
"""
Raw SHT31 Sensor Diagnostic
"""

import time
import sys
from ft4222_i2c import FT4222I2C

def main():
    print("=" * 60)
    print("RAW SHT31 SENSOR DIAGNOSTIC")
    print("=" * 60)
    print()
    
    try:
        i2c = FT4222I2C()
        i2c.open_device()
        
        print("Trying address 0x44...")
        
        # Try soft reset
        print("Soft reset...")
        i2c.write_i2c(0x44, b'\x30\xA2')
        time.sleep(0.015)
        
        print("\nReading serial number...")
        i2c.write_i2c(0x44, b'\x37\x80')
        time.sleep(0.01)
        serial_data = i2c.read_i2c(0x44, 6)
        print(f"RAW: {len(serial_data)} bytes: {serial_data.hex()}")
        
        if len(serial_data) == 6:
            print(f"Byte 0-2: {serial_data[0:2].hex()} CRC: 0x{serial_data[2]:02x}")
            print(f"Byte 3-5: {serial_data[3:5].hex()} CRC: 0x{serial_data[5]:02x}")
        
        print("\n---")
        print("\nTrying measurement (high repeatability)...")
        i2c.write_i2c(0x44, b'\x2C\x06')
        time.sleep(0.015)
        measure_data = i2c.read_i2c(0x44, 6)
        print(f"RAW: {len(measure_data)} bytes: {measure_data.hex()}")
        
        if len(measure_data) == 6:
            print(f"Temp: {measure_data[0:2].hex()} CRC: 0x{measure_data[2]:02x}")
            print(f"Hum:  {measure_data[3:5].hex()} CRC: 0x{measure_data[5]:02x}")
        
        print("\n---")
        print("\nChecking alternative address 0x45...")
        try:
            i2c.write_i2c(0x45, b'\x30\xA2')
            time.sleep(0.015)
            i2c.write_i2c(0x45, b'\x37\x80')
            time.sleep(0.01)
            alt_data = i2c.read_i2c(0x45, 6)
            print(f"Success! Address 0x45 responds: {alt_data.hex()}")
        except Exception as e:
            print(f"0x45: {e}")
            
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'i2c' in locals() and i2c.is_open:
            i2c.close_device()
    
    print()
    print("=" * 60)
    print("Check the following:")
    print("1. Wiring - SDA/SCL not reversed")
    print("2. Pull-up resistors (4.7kΩ to 3.3V)")
    print("3. Power supply (3.3V recommended)")
    print("4. Sensor I2C address (0x44 or 0x45)")

if __name__ == "__main__":
    main()
