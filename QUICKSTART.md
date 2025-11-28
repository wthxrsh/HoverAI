# HoverAI Quick Start Guide

## Prerequisites Check

1. **Ollama installed?**
   ```bash
   ollama --version
   ```
   If not installed: https://ollama.ai

2. **Model installed?**
   ```bash
   ollama pull deepseek-coder:6.7b
   ```
   Or use 7b version: `ollama pull deepseek-coder:7b`

3. **Python 3.10+?**
   ```bash
   python3 --version
   ```

4. **Node.js 16+?**
   ```bash
   node --version
   ```

## 5-Minute Setup

### Step 1: Start Backend (Terminal 1)

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

You should see: `Uvicorn running on http://0.0.0.0:3000`

### Step 2: Build Extension (Terminal 2)

```bash
cd extension
npm install
npm run compile
```

### Step 3: Test Backend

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

### Step 4: Run Extension

1. Open VS Code in this workspace
2. Press `F5` to launch Extension Development Host
3. In the new window, open any code file
4. Hover over code or select text and hover

## Troubleshooting

**Backend won't start:**
- Check if port 3000 is free: `lsof -i :3000` (Linux/Mac) or `netstat -ano | findstr :3000` (Windows)
- Verify Ollama is running: `ollama list`

**Extension shows no hover:**
- Open Developer Tools (Help → Toggle Developer Tools)
- Check Console for errors
- Verify backend is accessible: `curl http://localhost:3000/health`

**Ollama errors:**
- Ensure Ollama service is running: `ollama serve` (if not running as service)
- Test model directly: `ollama run deepseek-coder:6.7b`

## Next Steps

- Customize prompts in `backend/app.py` → `build_prompt()`
- Adjust debounce delay in VS Code settings
- Add more language-specific handling

