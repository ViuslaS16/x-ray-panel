#!/bin/bash
# ==========================================
# VLESS Auto-Setup Script for VPS
# ==========================================

# Make sure the script is run as root
if [ "$EUID" -ne 0 ]; then
  echo "Please run this script as root (e.g., use 'sudo bash setup.sh')"
  exit 1
fi

echo "Updating packages and installing Python..."
apt-get update -y > /dev/null 2>&1
apt-get install -y python3 curl openssl jq > /dev/null 2>&1

# Run the python generator interactively
python3 vless_generator.py

# Check if the generator successfully created the implementation script
if [ -f "vps_setup.sh" ]; then
    echo "Applying server configuration..."
    # Execute the generated script
    bash vps_setup.sh
    # Clean up the generated file after execution
    rm vps_setup.sh
else
    echo "Setup cancelled or failed. vps_setup.sh was not generated."
    exit 1
fi
