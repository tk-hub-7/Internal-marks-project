# Network Sharing Setup Guide

## 🌐 How to Share Form Links on Your Network

Your Flask application is configured to accept connections from other devices on your network.

### Step 1: Find Your IP Address

Run this command in PowerShell or Command Prompt:
```powershell
ipconfig
```

Look for **"IPv4 Address"** under your active network adapter (usually WiFi or Ethernet).
It will look something like: `192.168.1.100` or `10.0.0.50`

### Step 2: Update .env File

Open `.env` file and update the `APP_URL`:

**Before:**
```
APP_URL=http://localhost:5000
```

**After:** (replace with YOUR IP address)
```
APP_URL=http://192.168.1.100:5000
```

### Step 3: Restart the Application

1. Stop the current Flask app (Ctrl+C in terminal)
2. Run again: `python app.py`

### Step 4: Share the Link!

Now when you generate a form link, it will use your IP address instead of localhost.

**Example form link:**
```
http://192.168.1.100:5000/students/form/abc123?semester=1-1&branch=CSE
```

This link can be opened on:
- ✅ Other computers on the same WiFi
- ✅ Mobile phones on the same WiFi
- ✅ Tablets on the same WiFi

### ⚠️ Important Notes:

1. **Same Network Required**: All devices must be connected to the same WiFi/network
2. **Firewall**: Windows Firewall might block connections. If others can't access:
   - Go to Windows Firewall settings
   - Allow Python/Flask through the firewall
3. **IP Address Changes**: Your IP might change when you reconnect to WiFi
   - If links stop working, check your IP again with `ipconfig`
   - Update `.env` with the new IP

### 🔒 Security Note:

This setup is for **local network use only** (like in a classroom or office).
For internet access, you would need to deploy to a cloud service.

### Quick Test:

1. On your computer, open: `http://localhost:5000`
2. On another device (same WiFi), open: `http://YOUR-IP:5000`
3. Both should show the same website!

---

**Need Help?**
- Make sure Flask app is running
- Check that both devices are on the same WiFi
- Verify the IP address is correct
- Try disabling Windows Firewall temporarily to test
