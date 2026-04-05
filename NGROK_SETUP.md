# Using ngrok for Public URL (No IP Address Needed!)

## 🌐 What is ngrok?

ngrok creates a secure public URL (like `https://abc123.ngrok.io`) that tunnels to your local Flask app.
**No IP addresses, no firewall issues, works from anywhere!**

## 📥 Step 1: Install ngrok

### Option A: Download from Website
1. Go to: https://ngrok.com/download
2. Download ngrok for Windows
3. Extract the `ngrok.exe` file
4. Move it to your project folder: `C:\Users\Karthik\Desktop\miniproject2\`

### Option B: Using Chocolatey (if you have it)
```powershell
choco install ngrok
```

## 🔑 Step 2: Sign Up (Free)

1. Go to: https://dashboard.ngrok.com/signup
2. Sign up for a free account
3. Copy your authtoken from: https://dashboard.ngrok.com/get-started/your-authtoken

## ⚙️ Step 3: Configure ngrok

Run this command (replace YOUR_TOKEN with your actual token):
```powershell
ngrok config add-authtoken YOUR_TOKEN
```

## 🚀 Step 4: Start Your Flask App

Make sure Flask is running:
```powershell
python app.py
```

## 🌍 Step 5: Start ngrok

Open a **NEW** terminal/command prompt and run:
```powershell
ngrok http 5000
```

You'll see something like:
```
Forwarding   https://abc123-xyz.ngrok-free.app -> http://localhost:5000
```

## 📝 Step 6: Update .env

Copy the ngrok URL and update your `.env` file:
```
APP_URL=https://abc123-xyz.ngrok-free.app
```

**Don't include the trailing slash!**

## ✅ Step 7: Restart Flask

1. Stop Flask (Ctrl+C)
2. Run again: `python app.py`

## 🎉 Done! Share the Link!

Now when you generate a form link, it will look like:
```
https://abc123-xyz.ngrok-free.app/students/form/token123?semester=1-1&branch=CSE
```

This link works:
- ✅ On any device
- ✅ Anywhere in the world
- ✅ No firewall issues
- ✅ No IP address needed
- ✅ HTTPS (secure)

## 📱 Sharing

Just copy the form link and share via:
- WhatsApp
- Email
- SMS
- QR Code
- Any messaging app

Students can open it on their phones, tablets, or computers from anywhere!

## ⚠️ Important Notes:

1. **Keep both terminals running:**
   - Terminal 1: `python app.py`
   - Terminal 2: `ngrok http 5000`

2. **Free tier limits:**
   - URL changes each time you restart ngrok
   - 40 connections/minute
   - Session expires after 2 hours (just restart ngrok)

3. **For permanent URL:**
   - Upgrade to ngrok paid plan ($8/month)
   - Or deploy to a cloud service (Heroku, Railway, Render)

## 🔄 Quick Start Script

I'll create a batch file to make this easier!

---

## Alternative: localtunnel (Simpler but less reliable)

If you don't want to sign up for ngrok:

```powershell
# Install Node.js first, then:
npm install -g localtunnel

# Run (while Flask is running):
lt --port 5000
```

You'll get a URL like: `https://random-name.loca.lt`

---

## 🎯 Recommended: ngrok

ngrok is more reliable, faster, and has better features. It's the industry standard for local development tunneling.
