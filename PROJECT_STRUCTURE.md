# HoverAI Project Structure

```
HoverAI/
├── extension/                    # VS Code Extension (TypeScript)
│   ├── src/
│   │   └── extension.ts         # Main extension logic with HoverProvider
│   ├── package.json             # Extension manifest and dependencies
│   └── tsconfig.json            # TypeScript configuration
│
├── backend/                      # FastAPI Backend (Python)
│   ├── app.py                   # Main API server with Ollama integration
│   └── requirements.txt         # Python dependencies
│
├── .vscode/                      # VS Code workspace configuration
│   ├── launch.json              # Debug/run configuration
│   └── tasks.json               # Build tasks
│
├── README.md                     # Full documentation
├── QUICKSTART.md                 # Quick setup guide
├── PROJECT_STRUCTURE.md          # This file
├── .gitignore                    # Git ignore rules
├── start-backend.sh              # Linux/Mac startup script
└── start-backend.bat             # Windows startup script
```

## Key Files

### Extension (`extension/`)
- **extension.ts**: Implements `HoverProvider` interface
  - Detects hover events and selections
  - Debounces requests (400ms default)
  - Caches results per file-range
  - Renders markdown hover content

### Backend (`backend/`)
- **app.py**: FastAPI application
  - `/explain` endpoint for code explanations
  - Secret redaction before LLM calls
  - LRU cache with TTL
  - Ollama integration with async handling
  - JSON parsing with fallback

## Data Flow

1. User hovers over code in VS Code
2. Extension extracts code + context
3. Debounce delay (400ms)
4. HTTP POST to backend `/explain`
5. Backend checks cache
6. If not cached: redact secrets → build prompt → call Ollama
7. Parse JSON response
8. Cache result
9. Return to extension
10. Display in hover popup

## Configuration

Extension settings (VS Code):
- `hoverai.endpoint`: Backend URL
- `hoverai.hoverDelay`: Debounce delay
- `hoverai.enabled`: Toggle extension

Backend settings (app.py):
- Model: `deepseek-coder:6.7b`
- Cache TTL: 1 hour
- Cache size: 1000 entries
- Port: 3000

