#!/usr/bin/env python3
"""
SHT31 Diagnostic Test Script with Fixed pyft4222 API Handling
This script properly handles the pyft4222 v0.3.x API and error types
"""

import sys
import time
import traceback

print("=" * 60)
print("SHT31 DIAGNOSTIC TEST")
print("=" * 60)
print()

# Test 1: Check dependencies
print("[TEST 1] Checking dependencies...")
try:
    import pyft4222
    print(f"  ✓ pyft4222 installed")
except ImportError as e:
    print(f"  ✗ pyft4222 not found: {e}")
    print("  → Install with: pip install pyft4222")

try:
    import serial
    print(f"  ✓ pyserial installed")
except ImportError:
    print(f"  ✗ pyserial not found")

print()

# Test 2: Check FT4222 device detection
print("[TEST 2] Checking FT4222 device detection...")
try:
    import pyft4222 as ft
    
    dev_list = ft.get_device_info_list()
    print(f"  Found {len(dev_list)} FTDI device(s)")
    
    for i, dev in enumerate(dev_list):
        print(f"  Device {i}: Type={dev.dev_type.name}, IDX={dev.idx}, LocID={dev.loc_id}")
        print(f"           Serial: '{dev.serial_number}', Desc: '{dev.description}'")
    
    if len(dev_list) == 0:
        print("  ✗ No FTDI devices found")
        print("  → Check: USB connection, device drivers, udev rules")
    elif dev_list[0].dev_type.name == 'DEV_UNKNOWN':
        print("  ! Device type is unknown - may need driver update")
        
except Exception as e:
    print(f"  ✗ Error detecting devices: {e}")
    traceback.print_exc()

print()

# Test 3: Try to open FT4222 device
print("[TEST 3] Attempting to open FT4222 device...")
i2c = None
device = None

try:
    import pyft4222 as ft
    
    dev_list = ft.get_device_info_list()
    
    if len(dev_list) == 0:
        print("  ✗ No FTDI devices found - cannot continue tests")
        print("  → Please connect the FT4222 device and restart")
    else:
        print("  Trying to open device by index...")
        result = ft.open_by_idx(0)
        
        if hasattr(result, 'err'):
            print(f"  ✗ Failed to open device: {result.err}")
            print(f"  → Device status: {result.err.name}")
            
            if result.err.name == 'DEVICE_NOT_FOUND':
                print("    • Check: USB cable, device powered")
            elif result.err.name == 'DEVICE_NOT_OPENED':
                print("    • Check: Device permissions (run as root)")
            elif result.err.name == 'DEVICE_OPENED':
                print("    • Check: Device already in use")
            elif result.err.name == 'DEVICE_LIST_NOT_READY':
                print("    • Check: USB enumeration")
                
        else:
            print("  ✓ Device opened successfully (by index)")
            
            # Try to initialize I2C master
            print("  Initializing I2C master...")
            i2c_result = result.i2c_master_init()
            
            if hasattr(i2c_result, 'err'):
                print(f"  ✗ I2C master init failed: {i2c_result.err}")
            else:
                print("  ✓ I2C master initialized")
                device = result
                i2c_master = i2c_result
                
except Exception as open_err:
    print(f"  ✗ Exception opening device: {open_err}")
    traceback.print_exc()

print()

# Test 4: Scanning I2C bus if device initialized
if 'i2c_master' in locals():
    print("[TEST 4] Scanning I2C bus for devices...")
    print("  Scanning addresses 0x03 to 0x77...")
    
    found_devices = []
    for addr in range(0x03, 0x78):
        try:
            result = i2c_master.read(addr, 0)
            if hasattr(result, 'err'):
                pass  # Skip errors
            else:
                found_devices.append(addr)
                print(f"    Found device at 0x{addr:02X}")
        except:
            pass
    
    if not found_devices:
        print("  ✗ No I2C devices found")
        print("  → Check: SHT31 wiring, pull-up resistors, power")
        print("    • I2C pull-ups (4.7kΩ to 3.3V)")
        print("    • SDA/SCL wires not reversed")
        print("    • Power supply (3.3V recommended)")
        
    print()
    print("[TEST 5] Testing SHT31 communication...")
    
    SHT31_ADDR = 0x44
    CMD_SOFT_RESET = b'\x30\xA2'
    CMD_READ_SERIAL = b'\x37\x80'
    
    # Send soft reset
    try:
        write_result = i2c_master.write(SHT31_ADDR, CMD_SOFT_RESET)
        if hasattr(write_result, 'err'):
            print(f"  ✗ Soft reset failed: {write_result.err}")
        else:
            print(f"  ✓ Sent soft reset to 0x{SHT31_ADDR:02X}")
            time.sleep(0.015)
    except Exception as e:
        print(f"  ✗ Soft reset failed: {e}")
        
    # Try to read serial number
    try:
        result = i2c_master.read_write(SHT31_ADDR, CMD_READ_SERIAL, 6)
        
        if hasattr(result, 'err'):
            print(f"  ✗ Read failed: {result.err}")
            
            if result.err.name == 'DEVICE_NOT_OPENED':
                print("    • Try running as root (sudo python3 test_sht31_diagnostic.py)")
            elif result.err.name == 'DEVICE_IO_FAILED':
                print("    • Check: I2C wiring, sensor power")
                
        else:
            data = bytes(result)
            print(f"  ✓ Read serial number data: {data.hex()}")
            
            if data == b'\xff\xff\xff\xff\xff\xff':
                print("  ✗ Sensor returned all 0xFF - possible wiring issue")
            elif data == b'\x00\x00\x00\x00\x00\x00':
                print("  ✗ Sensor returned all 0x00 - possible wiring issue")
            else:
                print("  ✓ Data looks valid")
                
    except Exception as e:
        print(f"  ✗ Read failed: {e}")
        traceback.print_exc()

else:
    print("  Skipping I2C tests - device not initialized")

# Cleanup
if 'device' in locals() and device:
    try:
        print()
        print("Closing device...")
        device.uninitialize()
        print("  ✓ Device closed")
    except:
        pass

print()
print("=" * 60)
print("DIAGNOSTIC COMPLETE")
print("=" * 60)
