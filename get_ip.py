"""
Script to get your local IP address for network sharing
Run this to find your IP address to share the form links
"""

import socket

def get_local_ip():
    """Get the local IP address of this computer"""
    try:
        # Create a socket connection to determine local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Connect to a public DNS server (doesn't actually send data)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "Unable to determine IP"

if __name__ == '__main__':
    ip = get_local_ip()
    print("\n" + "="*60)
    print("📱 NETWORK SHARING SETUP")
    print("="*60)
    print(f"\n✓ Your Local IP Address: {ip}")
    print(f"\n📝 To share the application on your network:")
    print(f"   1. Update .env file:")
    print(f"      APP_URL=http://{ip}:5000")
    print(f"\n   2. Restart the Flask app with:")
    print(f"      python app.py")
    print(f"\n   3. Share this URL with others on the same network:")
    print(f"      http://{ip}:5000")
    print(f"\n   4. Form links will now use: http://{ip}:5000")
    print(f"\n⚠️  Note: Other devices must be on the same WiFi/network")
    print(f"⚠️  Make sure Windows Firewall allows Python/Flask")
    print("="*60 + "\n")
