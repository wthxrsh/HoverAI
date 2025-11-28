"""
HoverAI Backend - FastAPI server for code explanation using Ollama
"""
import re
import json
import hashlib
import asyncio
from typing import Optional, Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from cachetools import TTLCache
import ollama

app = FastAPI(title="HoverAI Backend")

# CORS middleware to allow VS Code extension to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cache: key -> explanation response, TTL of 1 hour
cache = TTLCache(maxsize=1000, ttl=3600)

# Common patterns for secrets (API keys, passwords, tokens, etc.)
SECRET_PATTERNS = [
    r'(?i)(api[_-]?key|apikey)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{20,})["\']?',
    r'(?i)(password|passwd|pwd)\s*[:=]\s*["\']?([^\s"\']{8,})["\']?',
    r'(?i)(token|secret|secret[_-]?key)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{20,})["\']?',
    r'(?i)(bearer)\s+([a-zA-Z0-9_\-\.]{20,})',
    r'(?i)(aws[_-]?access[_-]?key[_-]?id|aws[_-]?secret[_-]?access[_-]?key)\s*[:=]\s*["\']?([a-zA-Z0-9_\-/+=]{20,})["\']?',
]


def redact_secrets(text: str) -> str:
    """Redact potential secrets from code before sending to LLM."""
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = re.sub(pattern, r'\1 = "[REDACTED]"', redacted)
    return redacted


def create_cache_key(code: str, context: str, language: str, path: str) -> str:
    """Create a unique cache key for the code snippet."""
    content = f"{code}|{context}|{language}|{path}"
    return hashlib.sha256(content.encode()).hexdigest()


def build_prompt(code: str, context: str, language: str) -> str:
    """Build the prompt for the LLM."""
    prompt = f"""You are an expert software engineer. Analyze the following code and output ONLY valid JSON (no markdown, no code blocks, no explanations) matching this exact schema:

{{
  "summary": "Brief explanation in 40 words or less",
  "variables": ["variable1", "variable2"],
  "pitfall": "Potential issue or warning, or empty string if none"
}}

Language: {language}
Context (surrounding code):
{context}

Code to explain:
{code}

IMPORTANT: Output ONLY the JSON object, nothing else. No markdown code blocks, no explanations, just the JSON."""
    return prompt


async def call_ollama(prompt: str, model: str = "deepseek-coder:6.7b") -> str:
    """Call Ollama API to get explanation (runs sync call in thread pool)."""
    def _sync_ollama_call():
        """Synchronous Ollama call to run in thread pool."""
        return ollama.chat(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0.2,  # Lower temperature for faster, more deterministic responses
                "num_predict": 300,  # Reduced from 500 for faster responses
                "top_p": 0.9,
                "top_k": 40
            }
        )
    
    try:
        # Run synchronous Ollama call in thread pool to avoid blocking
        # Add timeout to prevent hanging
        response = await asyncio.wait_for(
            asyncio.to_thread(_sync_ollama_call),
            timeout=60.0  # 60 second timeout
        )
        # Extract content from response
        if isinstance(response, dict):
            return response.get('message', {}).get('content', '')
        return str(response)
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail=f"Ollama request timed out after 60 seconds. The model may be slow or overloaded."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ollama API error: {str(e)}. Make sure Ollama is running and the model is installed. Run: ollama pull {model}"
        )


def parse_json_response(response_text: str) -> Dict[str, Any]:
    """Parse JSON from LLM response, handling markdown code blocks."""
    if not response_text or not response_text.strip():
        return {
            "summary": "Empty response from LLM.",
            "variables": [],
            "pitfall": ""
        }
    
    # Remove markdown code blocks if present
    cleaned = response_text.strip()
    
    # Remove markdown code block markers
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]  # Remove ```json
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]  # Remove ```
    
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]  # Remove trailing ```
    
    cleaned = cleaned.strip()
    
    # Try to find JSON object in the response (more robust pattern)
    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', cleaned, re.DOTALL)
    if json_match:
        cleaned = json_match.group(0)
    
    # Try parsing as JSON
    try:
        parsed = json.loads(cleaned)
        # Validate structure
        if isinstance(parsed, dict):
            return {
                "summary": str(parsed.get("summary", "No summary available."))[:200],
                "variables": [str(v) for v in parsed.get("variables", [])[:4]],
                "pitfall": str(parsed.get("pitfall", ""))[:200]
            }
    except json.JSONDecodeError:
        pass
    
    # Fallback: try to extract fields manually with more flexible patterns
    summary_match = re.search(r'"summary"\s*:\s*"((?:[^"\\]|\\.)*)"', cleaned, re.DOTALL)
    variables_match = re.search(r'"variables"\s*:\s*\[(.*?)\]', cleaned, re.DOTALL)
    pitfall_match = re.search(r'"pitfall"\s*:\s*"((?:[^"\\]|\\.)*)"', cleaned, re.DOTALL)
    
    result = {
        "summary": summary_match.group(1) if summary_match else "Unable to parse explanation from LLM response.",
        "variables": [],
        "pitfall": pitfall_match.group(1) if pitfall_match else ""
    }
    
    if variables_match:
        var_list = re.findall(r'"((?:[^"\\]|\\.)*)"', variables_match.group(1))
        result["variables"] = var_list[:4]  # Max 4 items
    
    # Log the raw response for debugging if parsing fails
    if result["summary"] == "Unable to parse explanation from LLM response.":
        print(f"DEBUG: Failed to parse LLM response. Raw response: {response_text[:500]}")
    
    return result


class ExplainRequest(BaseModel):
    code: str
    context: str
    language: str
    path: str


class ExplainResponse(BaseModel):
    summary: str
    variables: list[str]
    pitfall: str


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "HoverAI Backend",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/explain", response_model=ExplainResponse)
async def explain_code(request: ExplainRequest):
    """
    Explain a code snippet using Ollama.
    
    - **code**: The code snippet to explain
    - **context**: Surrounding context (few lines around)
    - **language**: Programming language ID
    - **path**: File path (for caching)
    """
    # Redact secrets
    redacted_code = redact_secrets(request.code)
    redacted_context = redact_secrets(request.context)
    
    # Check cache
    cache_key = create_cache_key(redacted_code, redacted_context, request.language, request.path)
    if cache_key in cache:
        return cache[cache_key]
    
    # Build prompt
    prompt = build_prompt(redacted_code, redacted_context, request.language)
    
    # Call Ollama
    try:
        response_text = await call_ollama(prompt)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")
    
    # Parse response
    try:
        explanation = parse_json_response(response_text)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse LLM response: {str(e)}"
        )
    
    # Validate and format response
    result = ExplainResponse(
        summary=explanation.get("summary", "No summary available.")[:200],  # Limit length
        variables=explanation.get("variables", [])[:4],  # Max 4 items
        pitfall=explanation.get("pitfall", "")[:200]  # Limit length
    )
    
    # Cache the result
    cache[cache_key] = result
    
    return result


@app.get("/health")
async def health():
    """Health check with Ollama connectivity."""
    try:
        # Try to list models to verify Ollama is accessible
        try:
            models = ollama.list()
            model_list = models.get("models", [])
        except:
            model_list = []
        return {
            "status": "healthy",
            "ollama_connected": len(model_list) > 0,
            "models_available": len(model_list)
        }
    except Exception as e:
        return {
            "status": "degraded",
            "ollama_connected": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)

