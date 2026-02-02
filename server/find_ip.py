#!/usr/bin/env python3
"""
Helper script to find the local IP address of the server
Run this on Pop!_OS to get the IP address for the Windows client
"""

import socket
import subprocess

def get_local_ip():
    """Get the local IP address"""
    try:
        # Create a socket to determine local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None

def get_all_ips():
    """Get all network interfaces and their IPs"""
    try:
        result = subprocess.run(['ip', 'addr', 'show'], 
                              capture_output=True, text=True)
        return result.stdout
    except Exception:
        return None

if __name__ == "__main__":
    print("="*60)
    print("GESTURE SERVER - NETWORK INFORMATION")
    print("="*60)
    
    # Get primary IP
    local_ip = get_local_ip()
    if local_ip:
        print(f"\n✅ Primary IP Address: {local_ip}")
        print(f"\n📋 Use this IP on your Windows client:")
        print(f"   python gesture_client.py {local_ip}")
    else:
        print("\n❌ Could not determine primary IP address")
    
    # Get hostname
    try:
        hostname = socket.gethostname()
        print(f"\n🖥️  Hostname: {hostname}")
    except:
        pass
    
    # Show all network interfaces
    print("\n" + "="*60)
    print("ALL NETWORK INTERFACES:")
    print("="*60)
    
    all_ips = get_all_ips()
    if all_ips:
        # Parse and display relevant lines
        for line in all_ips.split('\n'):
            if 'inet ' in line and '127.0.0.1' not in line:
                print(line.strip())
    
    print("\n" + "="*60)
    print("💡 Tips:")
    print("   - Use the IP that starts with 192.168.x.x or 10.x.x.x")
    print("   - Make sure both PCs are on the same WiFi network")
    print("   - If using wired, connect both PCs to the same router")
    print("="*60)