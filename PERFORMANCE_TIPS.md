# Performance Tips for HoverAI

## Why is it slow?

HoverAI uses a local LLM (Ollama) which can take **10-30 seconds** to generate explanations, especially for the first request. This is normal behavior.

## What I've Added

1. **Loading Indicator**: Shows "Loading explanation..." immediately when you hover
2. **Caching**: Results are cached for 5 minutes, so hovering again is instant
3. **Optimized Settings**: Reduced token count and temperature for faster responses

## Performance Optimizations

### 1. First Request (Slow)
- **10-30 seconds**: Normal for LLM inference
- Shows loading indicator immediately
- Result is cached for future use

### 2. Subsequent Requests (Fast)
- **Instant**: Uses cached result
- Cache lasts 5 minutes per code snippet

### 3. Backend Optimizations

The backend now uses:
- Lower temperature (0.2) for faster responses
- Reduced token limit (300 instead of 500)
- 60-second timeout to prevent hanging

## How to Improve Performance

### Option 1: Use a Faster Model

If you have a faster model available:

```bash
# Pull a smaller/faster model
ollama pull codellama:7b
# or
ollama pull deepseek-coder:1.3b
```

Then update `backend/app.py` line 73:
```python
model: str = "codellama:7b"  # or your preferred model
```

### Option 2: Reduce Context Size

Edit `extension/src/extension.ts` line 53-60 to reduce context:

```typescript
// Change from 5 lines to 3 lines
const contextStart = Math.max(0, codeRange.start.line - 3);
const contextEnd = Math.min(document.lineCount - 1, codeRange.end.line + 3);
```

### Option 3: Increase Cache Time

Edit `extension/src/extension.ts` line 20:
```typescript
private readonly CACHE_TTL = 30 * 60 * 1000; // 30 minutes instead of 5
```

### Option 4: Reduce Debounce Delay

In VS Code settings, set:
```json
"hoverai.hoverDelay": 200
```

## Troubleshooting Slow Performance

### Check Backend Status

```bash
curl http://localhost:3000/health
```

### Check Ollama Status

```bash
ollama list
curl http://localhost:11434/api/tags
```

### Test Backend Directly

```bash
time curl -X POST http://localhost:3000/explain \
  -H "Content-Type: application/json" \
  -d '{
    "code": "def test():",
    "context": "def test():\n    pass",
    "language": "python",
    "path": "/test.py"
  }'
```

This will show you the actual response time.

## Expected Behavior

- **First hover**: 10-30 seconds (shows loading indicator)
- **Second hover (same code)**: Instant (cached)
- **Different code**: 10-30 seconds again (new request)

## Tips

1. **Be patient on first hover** - The LLM needs time to process
2. **Hover again after loading** - The result will be cached and instant
3. **Use smaller code snippets** - Less context = faster processing
4. **Check backend logs** - See actual processing time

## If It's Still Too Slow

Consider:
1. Using a smaller/faster model
2. Running Ollama with GPU acceleration (if available)
3. Reducing the context window
4. Using a cloud-based LLM API (requires code changes)

