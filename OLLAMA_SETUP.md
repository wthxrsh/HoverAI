# Ollama Setup and Verification Guide

## Quick Check

### 1. Check if Ollama is installed
```bash
ollama --version
```
✅ **Your status**: Ollama 0.13.0 is installed

### 2. Check if Ollama service is running
```bash
curl http://localhost:11434/api/tags
```
✅ **Your status**: Ollama service is running

### 3. Check if model is installed
```bash
ollama list
```
✅ **Your status**: `deepseek-coder:6.7b` is installed

### 4. Test Ollama directly
```bash
ollama run deepseek-coder:6.7b "What is Python?"
```
This should return a response from the model.

---

## If Ollama is NOT Running

### Start Ollama Service

**Option 1: Start as service (recommended)**
```bash
# Check if service exists
systemctl status ollama

# If service exists, start it
sudo systemctl start ollama

# Enable to start on boot
sudo systemctl enable ollama
```

**Option 2: Start manually**
```bash
ollama serve
```
Keep this terminal open - Ollama will run in the foreground.

**Option 3: Start in background**
```bash
ollama serve &
```

---

## If Ollama is NOT Installed

### Install Ollama (Linux/Fedora)

```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

Or download from: https://ollama.ai

After installation, start the service:
```bash
ollama serve
```

---

## If Model is NOT Installed

### Pull the Required Model

```bash
# Pull the model (this may take several minutes)
ollama pull deepseek-coder:6.7b

# Or use the 7b version
ollama pull deepseek-coder:7b
```

### Verify Model Installation

```bash
ollama list
```

You should see `deepseek-coder:6.7b` in the list.

---

## Troubleshooting

### Ollama service not responding

1. **Check if process is running:**
   ```bash
   ps aux | grep ollama
   ```

2. **Check if port 11434 is in use:**
   ```bash
   lsof -i :11434
   # or
   netstat -tulpn | grep 11434
   ```

3. **Restart Ollama:**
   ```bash
   # Kill existing process
   pkill ollama
   
   # Start again
   ollama serve
   ```

### Model not found

If you get "model not found" errors:

1. **List available models:**
   ```bash
   ollama list
   ```

2. **Pull the model:**
   ```bash
   ollama pull deepseek-coder:6.7b
   ```

3. **Test the model:**
   ```bash
   ollama run deepseek-coder:6.7b "test"
   ```

### Connection refused errors

If the backend can't connect to Ollama:

1. **Verify Ollama is running:**
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. **Check firewall (if applicable):**
   ```bash
   sudo firewall-cmd --list-ports
   ```

3. **Verify Ollama is listening:**
   ```bash
   netstat -tulpn | grep 11434
   ```

---

## Your Current Status ✅

Based on the checks:
- ✅ Ollama is installed (version 0.13.0)
- ✅ Ollama service is running
- ✅ Model `deepseek-coder:6.7b` is installed

**You're all set!** Ollama is ready to use with HoverAI.

---

## Quick Commands Reference

```bash
# Check Ollama status
ollama --version
curl http://localhost:11434/api/tags

# List installed models
ollama list

# Test a model
ollama run deepseek-coder:6.7b "Hello"

# Start Ollama (if not running)
ollama serve

# Pull a model
ollama pull deepseek-coder:6.7b
```

