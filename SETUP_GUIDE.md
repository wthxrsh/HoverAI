# HoverAI Setup Guide - Step by Step

## Step 1: Install Ollama and Model

### Install Ollama
```bash
# Linux (Fedora/RHEL)
curl -fsSL https://ollama.ai/install.sh | sh

# Or download from https://ollama.ai
```

### Verify Ollama is running
```bash
ollama --version
# Should show version number
```

### Pull the code model
```bash
ollama pull deepseek-coder:6.7b
# This may take a few minutes depending on your internet speed
```

### Test Ollama works
```bash
ollama run deepseek-coder:6.7b "What is Python?"
# Should return a response
```

---

## Step 2: Set Up Backend

### Navigate to backend directory
```bash
cd /home/wthxrsh/Desktop/HoverAI/backend
```

### Create virtual environment
```bash
python3 -m venv venv
```

### Activate virtual environment
```bash
# Linux/Mac
source venv/bin/activate

# Windows (if using)
# venv\Scripts\activate
```

You should see `(venv)` in your terminal prompt.

### Install dependencies
```bash
pip install -r requirements.txt
```

This installs:
- fastapi
- uvicorn
- pydantic
- ollama
- cachetools

### Start the backend server
```bash
python app.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:3000
```

**Keep this terminal open!** The backend needs to keep running.

---

## Step 3: Test Backend (Optional but Recommended)

Open a **new terminal** (keep backend running in the first one):

### Test health endpoint
```bash
curl http://localhost:3000/health
```

Expected response:
```json
{"status":"healthy","ollama_connected":true,"models_available":1}
```

### Test explain endpoint
```bash
curl -X POST http://localhost:3000/explain \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def hello():",
    "context": "def hello():\n    print(\"world\")",
    "language": "python",
    "path": "/test.py"
  }'
```

Expected response (may take 10-30 seconds):
```json
{
  "summary": "Defines a function named hello",
  "variables": [],
  "pitfall": ""
}
```

If this works, your backend is ready! ✅

---

## Step 4: Set Up Extension

### Open a new terminal (backend still running)

### Navigate to extension directory
```bash
cd /home/wthxrsh/Desktop/HoverAI/extension
```

### Install Node.js dependencies
```bash
npm install
```

This installs:
- @types/vscode
- @types/node
- typescript

### Compile TypeScript
```bash
npm run compile
```

You should see `out/extension.js` created.

### Watch mode (optional, for development)
```bash
npm run watch
```

This automatically recompiles when you change TypeScript files.

---

## Step 5: Run Extension in VS Code

### Open VS Code in the HoverAI workspace
```bash
cd /home/wthxrsh/Desktop/HoverAI
code .
```

Or open VS Code and File → Open Folder → `/home/wthxrsh/Desktop/HoverAI`

### Launch Extension Development Host

1. Press `F5` OR
2. Go to Run and Debug (Ctrl+Shift+D) → Select "Run Extension" → Press F5

A new VS Code window will open with `[Extension Development Host]` in the title.

---

## Step 6: Test the Extension

In the **Extension Development Host** window:

### Create a test file
1. File → New File
2. Save as `test.py` (or any code file)
3. Add some code:
```python
def calculate_sum(a, b):
    result = a + b
    return result

x = 10
y = 20
total = calculate_sum(x, y)
```

### Test hover
1. **Hover over a word**: Move your mouse over `calculate_sum` or `result`
   - Wait ~400ms
   - A popup should appear with explanation

2. **Select and hover**: 
   - Select a block of code (e.g., the entire function)
   - Hover over the selection
   - Explanation should appear

### Check for errors
- If nothing appears, open Developer Tools:
  - Help → Toggle Developer Tools
  - Check Console tab for errors

---

## Troubleshooting

### Backend won't start
```bash
# Check if port 3000 is in use
lsof -i :3000
# Or
netstat -tulpn | grep 3000

# Kill process if needed
kill -9 <PID>
```

### Extension shows no hover
1. Check backend is running: `curl http://localhost:3000/health`
2. Check VS Code Developer Console for errors
3. Verify extension is enabled in settings

### Ollama connection errors
```bash
# Check Ollama is running
ollama list

# If not, start it
ollama serve
```

### TypeScript compilation errors
```bash
cd extension
npm install
npm run compile
```

---

## Quick Commands Reference

### Start Backend (Terminal 1)
```bash
cd /home/wthxrsh/Desktop/HoverAI/backend
source venv/bin/activate
python app.py
```

### Build Extension (Terminal 2)
```bash
cd /home/wthxrsh/Desktop/HoverAI/extension
npm run watch  # Keeps compiling on changes
```

### Test Backend
```bash
curl http://localhost:3000/health
```

---

## Next: Customization

Once everything works:

1. **Adjust hover delay**: VS Code Settings → Search "hoverai.hoverDelay"
2. **Change model**: Edit `backend/app.py`, line 72: `model: str = "deepseek-coder:7b"`
3. **Modify prompt**: Edit `backend/app.py`, function `build_prompt()`
4. **Clear cache**: Command Palette (Ctrl+Shift+P) → "HoverAI: Clear Cache"

---

## Success Checklist

- [ ] Ollama installed and model pulled
- [ ] Backend starts without errors
- [ ] Health endpoint returns OK
- [ ] Explain endpoint returns JSON
- [ ] Extension compiles
- [ ] Extension Development Host opens
- [ ] Hover shows explanation popup

If all checked, you're ready to use HoverAI! 🎉

