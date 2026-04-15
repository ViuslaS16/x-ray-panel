# VLESS Server-Side Generator

A local Python utility designed to analyze existing `vless://` URLs and automatically generate a deployable server-side script and updated client connection links.

## Overview
This tool helps you clone the configuration logic of an existing working VLESS link to your own VPS. It securely asks for your new server IP and any custom SNIs (e.g., `zoom.us` or `dialog.lk` for specific data packages), and then automatically generates a Bash deployment script that handles installing `Xray-core` directly on your VPS.

## Features
- Intelligently parses VLESS parameters such as `TCP`, `encryption`, `TLS`, and `ALPN`.
- Output is a ready-to-use installation bash script (`vps_setup.sh`).
- Dynamically configures `config.json` rules for Xray.
- Automatically handles generating Self-Signed Certificates for TLS configurations.
- Prepares your new connection links directly in your terminal, adding the necessary `allowInsecure=1` flags where required.

## Prerequisites
- **Local Machine:** Python 3 installed.
- **Remote Server:** A VPS running Linux (Ubuntu 20.04/22.04 or Debian 11/12 recommended) with root access.

## Usage Guide

1. **Run the script locally:**
   Open your terminal and execute the Python file:
   ```bash
   python3 vless_generator.py
   ```

2. **Follow the interactive prompts:**
   - **VLESS link:** Insert the configuration link you wish to analyze.
   - **VPS IP Address:** Connect the link to the IP of the server you're hosting.
   - **Custom SNIs:** Input the target SNI(s) you intend to tunnel separated by commas.

3. **Deploy the generated Bash script:**
   - The script outputs a single file called `vps_setup.sh`.
   - Upload this file to your remote VPS server.
   - SSH into the server as `root` (or with `sudo` permissions) and run the setup script:
     ```bash
     sudo bash vps_setup.sh
     ```

4. **Connect:** 
   Copy the resulting customized VLESS links that were printed on your local terminal and import them into your preferred client application (e.g., v2rayN, Qv2ray, NapsternetV, v2rayNG).
# x-ray-panel
