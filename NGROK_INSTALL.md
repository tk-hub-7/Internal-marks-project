# Quick ngrok Setup Guide

## ⚠️ Error: 'ngrok' is not recognized

This means ngrok isn't installed yet. Follow these steps:

---

## 📥 STEP 1: Download ngrok

### Method 1: Direct Download (Recommended)

1. **Open your browser**
2. **Go to:** https://ngrok.com/download
3. **Click:** "Download for Windows" (the big blue button)
4. **Save** the ZIP file to your Downloads folder

---

## 📂 STEP 2: Extract ngrok

1. **Go to your Downloads folder**
2. **Find:** `ngrok-v3-stable-windows-amd64.zip` (or similar)
3. **Right-click** the ZIP file → **Extract All**
4. **Extract to:** `C:\Users\Karthik\Desktop\miniproject2\`
   
   OR just extract it and then:
   - Copy `ngrok.exe` 
   - Paste into: `C:\Users\Karthik\Desktop\miniproject2\`

---

## ✅ STEP 3: Verify ngrok is in Your Project Folder

Your project folder should now have:
```
miniproject2/
├── app.py
├── models.py
├── ngrok.exe          ← This file should be here!
├── requirements.txt
└── ... other files
```

---

## 🔑 STEP 4: Configure ngrok with Your Token

1. **Open Command Prompt**
2. **Navigate to your project:**
   ```powershell
   cd C:\Users\Karthik\Desktop\miniproject2
   ```

3. **Run this command** (replace TOKEN with your actual token):
   ```powershell
   ngrok.exe config add-authtoken YOUR_TOKEN_HERE
   ```

   Example:
   ```powershell
   ngrok.exe config add-authtoken 2abc123def456_YourActualTokenHere
   ```

---

## 🚀 STEP 5: Start ngrok

Still in the same Command Prompt, run:
```powershell
ngrok.exe http 5000
```

You should see:
```
ngrok                                                                           

Session Status                online
Account                       your-email@example.com
Version                       3.x.x
Region                        India (in)
Latency                       -
Web Interface                 http://127.0.0.1:4040
Forwarding                    https://abc123.ngrok-free.app -> http://localhost:5000

Connections                   ttl     opn     rt1     rt5     p50     p90
                              0       0       0.00    0.00    0.00    0.00
```

**Copy the Forwarding URL:** `https://abc123.ngrok-free.app`

---

## 📝 STEP 6: Update .env File

1. **Open** `.env` file in your project
2. **Find line 18:**
   ```
   APP_URL=http://10.110.109.112:5000
   ```
3. **Change to** (use YOUR ngrok URL):
   ```
   APP_URL=https://abc123.ngrok-free.app
   ```
4. **Save** the file

---

## 🔄 STEP 7: Restart Flask

1. **Go to the terminal running Flask**
2. **Press** `Ctrl+C` to stop it
3. **Run again:**
   ```powershell
   python app.py
   ```

---

## ✅ DONE! Test It

1. **Generate a form link** in your application
2. **Copy the link** - it should now look like:
   ```
   https://abc123.ngrok-free.app/students/form/xyz?semester=1-1&branch=CSE
   ```
3. **Share this link** - works on ANY device, ANYWHERE!

---

## 💡 Important Tips:

- **Keep both windows open:**
  - Window 1: Flask (`python app.py`)
  - Window 2: ngrok (`ngrok.exe http 5000`)

- **URL changes:** Every time you restart ngrok, you get a new URL
  - Update `.env` with the new URL
  - Restart Flask

- **Free tier:** URL expires after 2 hours, just restart ngrok

---

## 🆘 Still Having Issues?

### If ngrok.exe is in the folder but still not recognized:

Use the full path:
```powershell
.\ngrok.exe config add-authtoken YOUR_TOKEN
.\ngrok.exe http 5000
```

The `.\` tells Windows to look in the current folder.

---

## 🎯 Quick Checklist:

- [ ] Downloaded ngrok from https://ngrok.com/download
- [ ] Extracted ngrok.exe to project folder
- [ ] Signed up at https://dashboard.ngrok.com/signup
- [ ] Got authtoken from https://dashboard.ngrok.com/get-started/your-authtoken
- [ ] Ran: `ngrok.exe config add-authtoken TOKEN`
- [ ] Started ngrok: `ngrok.exe http 5000`
- [ ] Copied the https URL
- [ ] Updated APP_URL in .env
- [ ] Restarted Flask

---

**You're almost there! Just download ngrok.exe and put it in your project folder!** 🚀
