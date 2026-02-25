# SHT31 Temperature and Humidity Sensor Reader but not working :-(( 

A Python project to read data from the SHT31 temperature and humidity sensor using the FT4222 USB-to-I2C adapter.

## Hardware Configuration

- **Sensor**: SHT31 digital temperature and humidity sensor
- **Interface**: FT4222 USB-to-I2C adapter (Bitwizard board)
- **I2C Address**: Default 0x44, alternative 0x45
- **I2C Bus**: Connected to Bus 003 Device 003 (ID 0403:601c)

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install FT4222 Driver

#### Linux
```bash
# For Ubuntu/Debian
sudo apt-get install libftdi1

# For RedHat/CentOS
sudo yum install libftdi

# Or install from source
git clone https://github.com/raspberrypi/libftdi
cd libftdi
mkdir build
cd build
cmake ..
make
sudo make install
```

#### Windows
Download and install the FT4222 driver from the [FTDI website](https://ftdichip.com/drivers/d2xx-drivers/).

#### macOS
```bash
brew install libftdi
```

## Usage

### 1. Run the Main Application

```bash
python main.py
```

The application will:
- Initialize the FT4222 I2C interface
- Reset the SHT31 sensor
- Read and display the sensor's serial number
- Continuously read and display temperature (°C) and humidity (%) data
- Press Ctrl+C to stop

### 2. Verify Device Connection

To verify the FT4222 device is connected and recognized:

```bash
lsusb
```

You should see a device with ID `0403:601c` (Future Technology Devices International, Ltd FT4222).

## Project Structure

```
.
├── requirements.txt      # Python dependencies
├── ft4222_i2c.py         # FT4222 USB-to-I2C interface
├── sht31.py             # SHT31 sensor driver
├── main.py              # Main application
└── README.md            # Documentation
```

## Classes and Methods

### FT4222I2C
- `__init__(vid=0x0403, pid=0x601c)` - Initialize device
- `open_device()` - Open and initialize the FT4222
- `close_device()` - Close the FT4222
- `read_i2c(slave_address, length)` - Read data from I2C slave
- `write_i2c(slave_address, data)` - Write data to I2C slave
- `read_write_i2c(slave_address, write_data, read_length)` - Combined write-then-read transaction

### SHT31
- `__init__(i2c_interface, address=0x44)` - Initialize sensor
- `soft_reset()` - Perform soft reset
- `read_serial_number()` - Read sensor serial number
- `read_measurement(high_repeatability=True)` - Read temperature and humidity
- `_check_crc(data, crc)` - Validate data using CRC8

## Troubleshooting

### Common Issues

1. **Device Not Found**: Check USB connection and permissions.
   - Linux: Ensure user is in `dialout` group
   - Run: `sudo usermod -a -G dialout $USER`
   - Logout and login again

2. **Permission Denied**: 
   - Linux: Create a udev rule for FT4222
     ```bash
     sudo nano /etc/udev/rules.d/99-ftdi.rules
     ```
     Add:
     ```
     SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="601c", MODE="0666"
     ```
     Reload rules: `sudo udevadm control --reload-rules && sudo udevadm trigger`

3. **I2C Communication Errors**:
   - Check sensor wiring
   - Verify I2C address
   - Ensure pull-up resistors are correctly configured

## Technical Specifications

- **Temperature Range**: -40°C to 125°C
- **Temperature Accuracy**: ±0.3°C
- **Humidity Range**: 0% to 100% RH
- **Humidity Accuracy**: ±2% RH
- **I2C Speed**: Up to 400 kHz

## License

MIT License

## Contributing

Feel free to submit issues and enhancement requests.
