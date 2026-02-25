"""
FT4222 USB-to-I2C Interface Module (API v0.3.x compatible)
This module provides a Python interface for the FT4222 USB-to-I2C bridge
to communicate with I2C devices such as the SHT31 temperature sensor.
"""

import pyft4222 as ft
from typing import Optional

class FT4222I2C:
    """Class to handle FT4222 USB-to-I2C communication (pyft4222 v0.3.x)"""
    
    def __init__(self, vid: int = 0x0403, pid: int = 0x601c):
        """Initialize FT4222 device
        Args:
            vid: Vendor ID (default: 0x0403 for FTDI)
            pid: Product ID (default: 0x601c for FT4222)
        """
        self.vid = vid
        self.pid = pid
        self.device = None
        self.i2c_master = None
        self.is_open = False
    
    def open_device(self, kbps: int = 100) -> None:
        """Open and initialize the FT4222 device for I2C communication
        Args:
            kbps: I2C clock speed in kbps (default: 100kHz)
        """
        try:
            print("Scanning for FT4222 devices...")
            dev_list = ft.get_device_info_list()
            print(f"Found {len(dev_list)} FTDI device(s)")
            
            for i, dev in enumerate(dev_list):
                print(f"  Device {i}: {dev.dev_type.name} '{dev.description}'")
                
            result = ft.open_by_idx(0)
            
            if hasattr(result, 'err'):
                raise Exception(f"Failed to open device: {result.err} ({result.err.name})")
                
            self.device = result.val
            print("  ✓ Device opened successfully")
            
            print(f"Initializing I2C master at {kbps}kHz...")
            self.i2c_master = self.device.init_i2c_master(kbps)
            self.is_open = True
            print(f"  ✓ FT4222 device initialized as I2C master ({kbps}kHz)")
            
        except Exception as e:
            raise Exception(f"FT4222 initialization failed: {str(e)}")
    
    def close_device(self) -> None:
        if self.is_open and self.device is not None:
            try:
                self.device.close()
                self.is_open = False
                print("FT4222 device closed")
            except Exception as e:
                print(f"Error closing FT4222: {str(e)}")
    
    def read_i2c(self, slave_address: int, length: int) -> bytes:
        if not self.is_open or self.i2c_master is None:
            raise Exception("FT4222 device not initialized")
        
        try:
            result = self.i2c_master.read(slave_address, length)
            
            if hasattr(result, 'err'):
                raise Exception(f"I2C read failed: {result.err} ({result.err.name})")
                
            return bytes(result)
            
        except Exception as e:
            raise Exception(f"I2C read failed: {str(e)}")
    
    def write_i2c(self, slave_address: int, data: bytes) -> int:
        if not self.is_open or self.i2c_master is None:
            raise Exception("FT4222 device not initialized")
        
        try:
            result = self.i2c_master.write(slave_address, data)
            
            if hasattr(result, 'err'):
                raise Exception(f"I2C write failed: {result.err} ({result.err.name})")
                
            return result
            
        except Exception as e:
            raise Exception(f"I2C write failed: {str(e)}")
    
    def read_write_i2c(self, slave_address: int, write_data: bytes, read_length: int) -> bytes:
        if not self.is_open or self.i2c_master is None:
            raise Exception("FT4222 device not initialized")
        
        try:
            bytes_written = self.i2c_master.write(slave_address, write_data)
            if bytes_written != len(write_data):
                raise Exception(f"Only wrote {bytes_written}/{len(write_data)} bytes")
            
            import time
            time.sleep(0.01)
            
            result = self.i2c_master.read(slave_address, read_length)
            
            if hasattr(result, 'err'):
                raise Exception(f"I2C read failed: {result.err} ({result.err.name})")
                
            return bytes(result)
            
        except Exception as e:
            raise Exception(f"I2C read-write failed: {str(e)}")
