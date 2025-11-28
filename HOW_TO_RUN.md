# How to Run HoverAI Extension

## Step-by-Step Instructions

### 1. Make sure backend is running (Terminal 1)

```bash
cd /home/wthxrsh/Desktop/HoverAI/backend
source venv/bin/activate
python app.py
```

You should see: `Uvicorn running on http://0.0.0.0:3000`

**Keep this terminal open!**

---

### 2. Open VS Code in the HoverAI folder

```bash
cd /home/wthxrsh/Desktop/HoverAI
code .
```

Or:
- Open VS Code
- File → Open Folder
- Select `/home/wthxrsh/Desktop/HoverAI`

---

### 3. Launch the Extension

**Option A: Using F5 (Recommended)**

1. Press `F5` OR
2. Go to Run and Debug panel (Ctrl+Shift+D)
3. You'll see a dropdown at the top with "Run Extension"
4. Select "Run Extension" from the dropdown
5. Press `F5` or click the green play button

**Option B: Using Command Palette**

1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type: "Debug: Start Debugging"
3. Select "Run Extension"

---

### 4. Extension Development Host Window

A new VS Code window will open with `[Extension Development Host]` in the title bar.

**This is where you test the extension!**

---

### 5. Test the Extension

In the **Extension Development Host** window:

1. **Create or open a code file:**
   - File → New File
   - Save as `test.py` (or any code file)

2. **Add some code:**
   ```python
   def calculate_sum(a, b):
       result = a + b
       return result
   
   x = 10
   y = 20
   total = calculate_sum(x, y)
   ```

3. **Hover over code:**
   - Move your mouse over any word (e.g., `calculate_sum`, `result`)
   - Wait ~400ms
   - A popup should appear with an explanation!

4. **Or select and hover:**
   - Select a block of code
   - Hover over the selection
   - Explanation should appear

---

## Troubleshooting

### "Run Extension" not in dropdown

1. Make sure you're in the HoverAI workspace folder
2. Check that `.vscode/launch.json` exists
3. Reload VS Code: `Ctrl+Shift+P` → "Developer: Reload Window"

### Extension Development Host opens but nothing happens

1. **Check backend is running:**
   ```bash
   curl http://localhost:3000/health
   ```

2. **Open Developer Tools in Extension Host:**
   - Help → Toggle Developer Tools
   - Check Console tab for errors

3. **Check extension is loaded:**
   - Look for "HoverAI extension is now active!" in the console

### No hover popup appears

1. **Verify backend is accessible:**
   ```bash
   curl http://localhost:3000/health
   ```

2. **Check extension settings:**
   - File → Preferences → Settings
   - Search for "hoverai"
   - Verify `hoverai.enabled` is `true`
   - Check `hoverai.endpoint` is `http://localhost:3000/explain`

3. **Check Developer Console:**
   - Help → Toggle Developer Tools
   - Look for errors or connection issues

### TypeScript compilation errors

If you see compilation errors:

```bash
cd /home/wthxrsh/Desktop/HoverAI/extension
npm run compile
```

---

## Quick Reference

| Action | Shortcut/Command |
|--------|----------------|
| Start Debugging | `F5` |
| Run and Debug Panel | `Ctrl+Shift+D` |
| Command Palette | `Ctrl+Shift+P` |
| Toggle Developer Tools | `Help → Toggle Developer Tools` |
| Reload Window | `Ctrl+Shift+P` → "Developer: Reload Window" |

---

## What to Expect

When you hover over code:
- **Summary**: Brief explanation (≤40 words)
- **Variables**: List of variables used (max 4)
- **Pitfall**: Potential issues or warnings (if any)

The first hover may take 10-30 seconds (LLM processing), subsequent hovers on the same code are cached and instant!

---

## Development Tips

### Watch Mode (Auto-compile)

In a separate terminal:
```bash
cd /home/wthxrsh/Desktop/HoverAI/extension
npm run watch
```

This automatically recompiles TypeScript when you make changes.

### Clear Cache

In the Extension Development Host:
- `Ctrl+Shift+P` → "HoverAI: Clear Cache"

---

## Success Checklist

- [ ] Backend running on port 3000
- [ ] VS Code opened in HoverAI folder
- [ ] Extension Development Host window opened
- [ ] Code file open in Extension Host
- [ ] Hover over code shows explanation popup

If all checked, you're successfully running HoverAI! 🎉

