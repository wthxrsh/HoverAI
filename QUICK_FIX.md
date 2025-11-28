# Quick Fix: Backend Not Running

## The Problem
The extension is slow because **the backend server is not running**.

## The Solution

### Start the Backend (Required!)

Open a terminal and run:

```bash
cd /home/wthxrsh/Desktop/HoverAI/backend
source venv/bin/activate
python app.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:3000
```

**Keep this terminal open!** The backend must stay running.

### Then Test the Extension

1. Make sure backend is running (see above)
2. In VS Code, press `F5` to launch Extension Development Host
3. Hover over code - you'll see a loading indicator, then the explanation

## What I Fixed

1. ✅ **Loading Indicator**: Shows "Loading explanation..." immediately
2. ✅ **Better Error Messages**: Shows if backend is not connected
3. ✅ **Optimized Backend**: Faster response times (reduced tokens, lower temperature)
4. ✅ **Timeout Protection**: 60-second timeout to prevent hanging

## Expected Behavior

- **First hover**: Shows loading → Takes 10-30 seconds → Shows explanation
- **Second hover (same code)**: Instant (cached)
- **If backend not running**: Shows error message immediately

## Quick Check

Test if backend is running:
```bash
curl http://localhost:3000/health
```

If you see JSON response, backend is running ✅
If you see "Connection refused", start the backend!

