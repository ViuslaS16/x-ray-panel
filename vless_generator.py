#!/usr/bin/env python3
import urllib.parse
import json
import sys
import os

def parse_vless(link):
    parsed = urllib.parse.urlparse(link)
    if parsed.scheme != 'vless':
        print("Error: Not a VLESS link")
        sys.exit(1)
    
    query = dict(urllib.parse.parse_qsl(parsed.query))
    return {
        'uuid': parsed.username,
        'address': parsed.hostname,
        'port': parsed.port,
        'type': query.get('type', 'tcp'),
        'encryption': query.get('encryption', 'none'),
        'security': query.get('security', 'none'),
        'sni': query.get('sni', ''),
        'alpn': query.get('alpn', ''),
        'remark': urllib.parse.unquote(parsed.fragment)
    }

def main():
    print("=== Server-Side VLESS Script Generator ===")
    print("This tool takes your existing VLESS link, and builds a ")
    print("bash script you can run on your VPS to set up an identical server.\n")

    link = input("Enter the VLESS link to analyze:\n> ").strip()
    if not link:
        print("Link is required.")
        sys.exit(1)
        
    try:
        data = parse_vless(link)
    except Exception as e:
        print(f"Failed to parse link: {e}")
        return

    print("\n--- Extracted Data ---")
    for k, v in data.items():
        print(f"{k.capitalize()}: {v if v else '(None)'}")
    print("----------------------\n")
    
    # Auto-detect VPS public IP to make it easier on the server
    try:
        import urllib.request
        default_ip = urllib.request.urlopen('https://ifconfig.me/ip', timeout=3).read().decode('utf8').strip()
    except Exception:
        default_ip = ""

    if default_ip:
        vps_ip = input(f"Enter the IP Address of your VPS [Press Enter to use {default_ip}]:\n> ").strip()
        if not vps_ip:
            vps_ip = default_ip
    else:
        vps_ip = input("Enter the IP Address of your VPS:\n> ").strip()
        
    if not vps_ip:
        print("VPS IP is required.")
        return
        
    snis_input = input("Enter your custom SNIs (comma-separated, e.g. zoom.us, dialog.lk):\n> ").strip()
    snis = [s.strip() for s in snis_input.split(',') if s.strip()]
    if not snis:
        print("No SNIs provided, keeping original SNI.")
        snis = [data['sni']] if data['sni'] else ["none"]
    
    print("\nGenerating server setup script...")
    
    port = data['port'] or 443
    
    inbound_settings = {
        "clients": [{"id": data['uuid'], "flow": ""}],
        "decryption": "none",
        "fallbacks": []
    }
    
    stream_settings = {
        "network": data['type'],
        "security": data['security']
    }
    
    if data['security'] == 'tls':
        stream_settings["tlsSettings"] = {
            "certificates": [
                {
                    "certificateFile": "/usr/local/etc/xray/cert.crt",
                    "keyFile": "/usr/local/etc/xray/private.key"
                }
            ],
            "alpn": data['alpn'].split(',') if data['alpn'] else ["h2", "http/1.1"]
        }
        
    config = {
        "log": {"loglevel": "warning"},
        "inbounds": [{
            "port": port,
            "protocol": "vless",
            "settings": inbound_settings,
            "streamSettings": stream_settings
        }],
        "outbounds": [
            {"protocol": "freedom", "settings": {}},
            {"protocol": "blackhole", "settings": {}, "tag": "blocked"}
        ]
    }
    
    config_json = json.dumps(config, indent=2)
    
    bash_script = f"""#!/bin/bash
# Automatically generated setup script for VLESS Xray Server
# Requirements: Ubuntu 20.04/22.04 or Debian 11/12

set -e

if [ "$EUID" -ne 0 ]; then
  echo "Please run as root (use sudo)"
  exit 1
fi

echo "[1/4] Installing necessary packages..."
apt-get update -y
apt-get install -y curl jq openssl

echo "[2/5] Optimizing Network with TCP BBR..."
cat << 'EOF' >> /etc/sysctl.conf
net.core.default_qdisc=fq
net.ipv4.tcp_congestion_control=bbr
EOF
sysctl -p

echo "[3/5] Installing Xray-core..."
bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install

echo "[4/5] Setting up configuration..."
cat << 'EOF' > /usr/local/etc/xray/config.json
{config_json}
EOF

if [ "{data['security']}" = "tls" ]; then
    echo "[5/5] Generating self-signed certificate for TLS..."
    openssl req -newkey rsa:2048 -nodes -keyout /usr/local/etc/xray/private.key \\
      -x509 -days 3650 -out /usr/local/etc/xray/cert.crt \\
      -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost" \\
      2>/dev/null
    chown nobody:nogroup /usr/local/etc/xray/private.key /usr/local/etc/xray/cert.crt || true
fi

echo "Restarting Xray service..."
systemctl restart xray
systemctl enable xray

echo "========================================="
echo "Setup Complete!"
echo "Your VLESS server is now running on port {port}."
echo "========================================="
"""
    
    with open("vps_setup.sh", "w") as f:
        f.write(bash_script)
    os.chmod("vps_setup.sh", 0o755)
    
    print("\n[+] Created 'vps_setup.sh'. Upload this to your VPS and run it as root:")
    print("    sudo bash vps_setup.sh\n")
    
    print("=========================================")
    print("==          YOUR VLESS LINKS           ==")
    print("=========================================")
    
    for sni in snis:
        query_params = {
            "type": data['type'],
            "encryption": data['encryption'],
            "security": data['security'],
            "sni": sni,
            "alpn": data['alpn']
        }
        if data['security'] == 'tls':
            query_params["allowInsecure"] = "1"
            
        query_string = urllib.parse.urlencode({k: v for k, v in query_params.items() if v})
        fragment = urllib.parse.quote(f"MyVPS_{sni[:6]}")
        new_link = f"vless://{data['uuid']}@{vps_ip}:{port}?{query_string}#{fragment}"
        print(f"\n-> SNI: {sni}")
        print(new_link)

    print("\n[!] Copy the links above and import them into your VPN app.")

if __name__ == "__main__":
    main()
