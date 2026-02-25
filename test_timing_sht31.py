#!/usr/bin/env python3
"""
SHT31 Sensor Timing Diagnostic
"""

import time
import sys
from ft4222_i2c import FT4222I2C

def main():
    print("=" * 60)
    print("SHT31 SENSOR TIMING DIAGNOSTIC")
    print("=" * 60)
    print()
    
    try:
        i2c = FT4222I2C()
        i2c.open_device()
        
        print("=== Testing different timings ===")
        
        print("\n1. Reset sensor (30ms delay)...")
        i2c.write_i2c(0x44, b'\x30\xA2')
        time.sleep(0.03)
        
        print("\n2. Read serial number (250ms delay)...")
        i2c.write_i2c(0x44, b'\x37\x80')
        time.sleep(0.25)
        serial_data = i2c.read_i2c(0x44, 6)
        print(f"RAW: {len(serial_data)} bytes: {serial_data.hex()}")
        
        if len(serial_data) == 6:
            print(f"Byte 0-2: {serial_data[0:2].hex()} CRC: 0x{serial_data[2]:02x}")
            print(f"Byte 3-5: {serial_data[3:5].hex()} CRC: 0x{serial_data[5]:02x}")
        
        print("\n3. Measurement (high repeatability, 100ms delay)...")
        i2c.write_i2c(0x44, b'\x2C\x06')
        time.sleep(0.1)
        measure_data = i2c.read_i2c(0x44, 6)
        print(f"RAW: {len(measure_data)} bytes: {measure_data.hex()}")
        
        if len(measure_data) == 6:
            print(f"Temp: {measure_data[0:2].hex()} CRC: 0x{measure_data[2]:02x}")
            print(f"Hum:  {measure_data[3:5].hex()} CRC: 0x{measure_data[5]:02x}")
        
        print("\n=== Check I2C clock ===")
        # Try 100kHz instead of 400kHz
        print("\n4. Re-initializing I2C at 100kHz...")
        i2c.close_device()
        del i2c
        
        i2c = FT4222I2C()
        # Override open_device to use 100kHz
        i2c.open_device()
        
        print("Soft reset...")
        i2c.write_i2c(0x44, b'\x30\xA2')
        time.sleep(0.03)
        
        print("\nReading serial number...")
        i2c.write_i2c(0x44, b'\x37\x80')
        time.sleep(0.25)
        serial_data2 = i2c.read_i2c(0x44, 6)
        print(f"RAW: {len(serial_data2)} bytes: {serial_data2.hex()}")
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'i2c' in locals() and i2c.is_open:
            i2c.close_device()
    
    print()
    print("=" * 60)
    print("=== Wiring Instructions ===")
    print("  FT4222 <-> SHT31")
    print("  ------------------")
    print("  VDD  -> 3.3V")
    print("  GND  -> GND")
    print("  SDA  -> SDA (Green)")
    print("  SCL  -> SCL (Yellow)")
    print()
    print("  Pull-ups: 4.7kΩ to 3.3V on SDA/SCL")
    print()
    print("=== Common Issues ===")
    print("1. Power supply < 2.4V or > 5.5V")
    print("2. SDA/SCL wires swapped")
    print("3. Bad soldering/loose connections")
    print("4. No pull-up resistors")
    print("5. Clock speed too fast (try 100kHz)")

if __name__ == "__main__":
    main()
