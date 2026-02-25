"""
SHT31 Temperature and Humidity Sensor Module
This module provides an interface to read temperature and humidity data from
the SHT31 sensor connected via I2C using the FT4222 USB-to-I2C adapter.
"""

import time
from typing import Tuple, Optional
from ft4222_i2c import FT4222I2C

class SHT31:
    """Class to handle SHT31 sensor operations"""
    
    DEFAULT_ADDRESS = 0x44
    ALTERNATE_ADDRESS = 0x45
    
    CMD_SOFT_RESET = b'\x30\xA2'
    CMD_READ_SERIAL = b'\x37\x80'
    CMD_MEASURE_HIGH = b'\x2C\x06'
    CMD_MEASURE_MEDIUM = b'\x2C\x0D'
    CMD_MEASURE_LOW = b'\x2C\x10'
    
    def __init__(self, i2c_interface: FT4222I2C, address: int = DEFAULT_ADDRESS):
        self.i2c = i2c_interface
        self.address = address
        self.serial_number = None
    
    def soft_reset(self) -> None:
        """Perform soft reset of the sensor"""
        try:
            self.i2c.write_i2c(self.address, self.CMD_SOFT_RESET)
            time.sleep(0.015)
        except Exception as e:
            raise Exception(f"SHT31 soft reset failed: {str(e)}")
    
    def read_serial_number(self) -> int:
        """Read sensor serial number"""
        try:
            # Write command
            self.i2c.write_i2c(self.address, self.CMD_READ_SERIAL)
            time.sleep(0.01)
            
            # Read response
            data = self.i2c.read_i2c(self.address, 6)
            
            if len(data) != 6:
                raise Exception(f"Expected 6 bytes, got {len(data)}")
            
            # Check for all-zero data
            if data == b'\x00\x00\x00\x00\x00\x00':
                return 0
            
            # Verify CRC for first 2 bytes
            if not self._check_crc(data[0:2], data[2]):
                raise Exception("Serial number CRC check failed (bytes 0-2)")
                
            # Verify CRC for last 2 bytes
            if not self._check_crc(data[3:5], data[5]):
                raise Exception("Serial number CRC check failed (bytes 3-5)")
                
            self.serial_number = (data[0] << 24) | (data[1] << 16) | (data[3] << 8) | data[4]
            return self.serial_number
            
        except Exception as e:
            raise Exception(f"Failed to read serial number: {str(e)}")
    
    def read_measurement(self, high_repeatability: bool = True) -> Tuple[float, float]:
        """Read temperature and humidity"""
        try:
            cmd = self.CMD_MEASURE_HIGH if high_repeatability else self.CMD_MEASURE_MEDIUM
            
            self.i2c.write_i2c(self.address, cmd)
            time.sleep(0.015)
            
            data = self.i2c.read_i2c(self.address, 6)
            
            if len(data) != 6:
                raise Exception(f"Expected 6 bytes, got {len(data)}")
                
            if data == b'\x00\x00\x00\x00\x00\x00':
                raise Exception("Sensor returned all-zero data - check wiring")
                
            if not self._check_crc(data[0:2], data[2]):
                raise Exception("Temperature CRC check failed")
                
            if not self._check_crc(data[3:5], data[5]):
                raise Exception("Humidity CRC check failed")
                
            temp = -45 + (175 * ((data[0] << 8) | data[1]) / 65535.0)
            hum = 100 * ((data[3] << 8) | data[4]) / 65535.0
            
            return temp, hum
            
        except Exception as e:
            raise Exception(f"Measurement failed: {str(e)}")
    
    def _check_crc(self, data: bytes, crc: int) -> bool:
        """Calculate and check CRC8 for SHT31 data"""
        if len(data) != 2:
            return False
            
        polynomial = 0x31
        crc_result = 0xFF
        
        for byte in data:
            crc_result ^= byte
            for _ in range(8):
                if crc_result & 0x80:
                    crc_result = (crc_result << 1) ^ polynomial
                else:
                    crc_result <<= 1
                crc_result &= 0xFF
                
        return crc_result == crc
