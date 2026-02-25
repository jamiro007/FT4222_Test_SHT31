#!/bin/bash
# SHT31 Test Environment Setup Script
# Run this on your machine with FT4222 and SHT31 hardware connected

set -e

echo "=========================================="
echo "SHT31 Sensor Test Environment Setup"
echo "=========================================="
echo ""

# Check if running on Linux (may need FTDI drivers)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "[Linux detected] Checking for FTDI drivers..."
    
    # Check if FTDI drivers are loaded
    if lsmod | grep -q ftdi_sio; then
        echo "  ✓ FTDI serial driver loaded"
    else
        echo "  ! FTDI driver not loaded. You may need to:"
        echo "    sudo modprobe ftdi_sio"
    fi
    
    # Check USB permissions
    echo ""
    echo "[Linux] Checking USB permissions..."
    if ls /dev/bus/usb/*/ftdi* 2>/dev/null; then
        echo "  ✓ FTDI device found"
        echo "  ! If permission denied, add udev rule or run with sudo"
    fi
fi

# Install Python dependencies
echo ""
echo "[Python] Installing dependencies..."
pip3 install -r requirements.txt

# Verify installation
echo ""
echo "[Verification] Checking installed packages..."
python3 -c "import pyft4222; print(f'  ✓ pyft4222 version: {pyft4222.__version__}')"
python3 -c "import serial; print('  ✓ pyserial installed')"

# List available FTDI devices
echo ""
echo "[Hardware] Checking for FT4222 devices..."
python3 -c "
import pyft4222 as ft
from pyft4222.wrapper import PortType
devices = ft.get_device_info_list()
print(f'  Found {len(devices)} device(s)')
for i, d in enumerate(devices):
    print(f'  [{i}] VID:0x{d.vid:04x} PID:0x{d.pid:04x} Type:{d.type}')
"

echo ""
echo "=========================================="
echo "Setup complete! Running diagnostic test..."
echo "=========================================="
echo ""

# Run diagnostic
python3 test_sht31_diagnostic.py

echo ""
echo "=========================================="
echo "To start SHT31 readings, run:"
echo "  python3 main.py"
echo "=========================================="
