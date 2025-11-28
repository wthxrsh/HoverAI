# HoverAI

A VS Code extension that provides AI-powered code explanations when you hover over code. The extension uses a local LLM (Ollama) to generate structured explanations, making it perfect for understanding code without sending data to external services.

## Features

- 🎯 **Smart Hover Detection**: Detects hovered words or selected code blocks
- ⚡ **Debounced Requests**: Prevents API spam with configurable delay (default: 400ms)
- 🧠 **Local LLM**: Uses Ollama with deepseek-coder model for privacy
- 💾 **Intelligent Caching**: Caches explanations per file-range to avoid reprocessing
- 🔒 **Secret Redaction**: Automatically redacts potential secrets before sending to LLM
- 📊 **Structured Output**: Shows summary, variables, and potential pitfalls

## Architecture

```
VS Code Extension (TypeScript)
    ↓ HTTP POST
FastAPI Backend (Python)
    ↓ API Call
Ollama (Local LLM)
    ↓ JSON Response
VS Code Hover Popup
```

## Prerequisites

1. **Node.js** (v16+) and npm
2. **Python** 3.10+
3. **Ollama** installed and running
4. **deepseek-coder model** installed in Ollama

### Installing Ollama and Model

```bash
# Install Ollama (Linux)
curl -fsSL https://ollama.ai/install.sh | sh

# Or download from https://ollama.ai

# Pull the model
ollama pull deepseek-coder:6.7b
# Or use 7b version:
# ollama pull deepseek-coder:7b
```

## Setup Instructions

### 1. Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Extension Setup

```bash
cd extension
npm install
npm run compile
```

### 3. Running the Services

#### Option A: Manual (Two Terminals)

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python app.py
```

**Terminal 2 - Extension Development:**
```bash
cd extension
npm run watch  # Keeps TypeScript compiled
```

Then press `F5` in VS Code to launch the Extension Development Host.

#### Option B: Using Helper Scripts

```bash
# Start backend (Linux/Mac)
./start-backend.sh

# Start backend (Windows)
start-backend.bat
```

## Configuration

The extension can be configured in VS Code settings:

- `hoverai.endpoint`: Backend API endpoint (default: `http://localhost:3000/explain`)
- `hoverai.hoverDelay`: Delay in milliseconds before triggering hover (default: `400`)
- `hoverai.enabled`: Enable/disable the extension (default: `true`)

## Usage

1. **Hover over a word**: Simply hover your mouse over any code symbol
2. **Select and hover**: Select a code block and hover over it for explanation
3. **Wait for explanation**: After the debounce delay, a popup will appear with:
   - Summary (≤40 words)
   - Variables used (max 4)
   - Potential pitfalls

## API Endpoint

### POST `/explain`

Request body:
```json
{
  "code": "def hello():",
  "context": "surrounding code...",
  "language": "python",
  "path": "/path/to/file.py"
}
```

Response:
```json
{
  "summary": "Defines a function named hello",
  "variables": [],
  "pitfall": ""
}
```

## Development

### Building the Extension

```bash
cd extension
npm run compile
```

### Testing the Backend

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

### Health Check

```bash
curl http://localhost:3000/health
```

## Troubleshooting

### Backend not responding

1. Check if Ollama is running: `ollama list`
2. Verify the model is installed: `ollama list | grep deepseek-coder`
3. Check backend logs for errors
4. Ensure port 3000 is not in use

### Extension not showing hovers

1. Check VS Code Developer Console (Help → Toggle Developer Tools)
2. Verify backend is running and accessible
3. Check extension configuration in VS Code settings
4. Try clearing cache: `Ctrl+Shift+P` → "HoverAI: Clear Cache"

### Ollama connection errors

1. Ensure Ollama is running: `ollama serve` (if not running as service)
2. Test Ollama directly: `ollama run deepseek-coder:6.7b`
3. Check firewall settings

## Project Structure

```
HoverAI/
├── extension/           # VS Code extension
│   ├── src/
│   │   └── extension.ts # Main extension logic
│   ├── package.json
│   └── tsconfig.json
├── backend/             # FastAPI backend
│   ├── app.py          # Main API server
│   └── requirements.txt
├── README.md
└── .gitignore
```

## Suggested Improvements

1. **AST Parsing**: Use language servers to extract more semantic information
2. **Streaming Responses**: Stream LLM output for faster perceived performance
3. **Better UI**: Enhanced markdown rendering with syntax highlighting
4. **Multi-model Support**: Allow users to choose different Ollama models
5. **Context Window Management**: Better handling of large code blocks
6. **Error Recovery**: Retry logic and fallback explanations
7. **Telemetry**: Optional usage analytics (privacy-preserving)
8. **Language-Specific Prompts**: Optimized prompts per programming language
9. **Batch Processing**: Process multiple hovers in parallel
10. **Offline Mode**: Cache common patterns for offline use

## License

MIT

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

# HoverAI
