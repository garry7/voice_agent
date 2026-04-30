"""
AI/LLM module using OpenRouter (or OpenAI direct).
Handles all natural language understanding and response generation.
"""

import os
import requests
import json
from typing import Optional
from config import OPENROUTER_API_KEY, MODEL, SYSTEM_PROMPT
import logging

logger = logging.getLogger(__name__)


def _detect_provider(api_key: str) -> tuple[str, str]:
    """
    Detect which provider to use based on API key prefix.
    
    Returns:
        (base_url, provider_name)
    """
    if api_key.startswith("sk-or-"):
        return "https://openrouter.ai/api/v1", "OpenRouter"
    elif api_key.startswith("sk-"):
        return "https://api.openai.com/v1", "OpenAI"
    else:
        raise ValueError(f"Unknown API key format: {api_key[:10]}...")


def ask_ai(user_input: str, system_prompt: Optional[str] = None) -> str:
    """
    Send user input to AI and get response.
    
    Args:
        user_input: The user's spoken text
        system_prompt: Override system prompt (optional)
    
    Returns:
        AI response text, or error message
    """
    if not OPENROUTER_API_KEY:
        return "Please set OPENAI_API_KEY in .env file"
    
    # Detect provider and set base URL
    try:
        base_url, provider = _detect_provider(OPENROUTER_API_KEY)
    except ValueError as e:
        logger.error(str(e))
        return "Invalid API key format"
    
    # Use provided system prompt or default
    sys_prompt = system_prompt or SYSTEM_PROMPT
    
    # Build request
    url = f"{base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # OpenRouter requires referer and title headers
    if provider == "OpenRouter":
        headers["HTTP-Referer"] = "http://localhost:3000"
        headers["X-Title"] = "Voice Assistant"
    
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_input}
        ],
        "max_tokens": 150,
        "temperature": 0.7
    }
    
    logger.info(f"Sending to {provider} (model: {MODEL})...")
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            ai_message = data["choices"][0]["message"]["content"].strip()
            logger.info(f"AI response: {ai_message[:50]}...")
            return ai_message
        else:
            error_detail = response.json().get("error", {}).get("message", response.text[:100])
            logger.error(f"API error {response.status_code}: {error_detail}")
            
            # Provide user-friendly messages
            if response.status_code == 401:
                return "API key is invalid or expired. Please check your .env file."
            elif response.status_code == 402:  # OpenRouter insufficient credits
                return "Insufficient credits. Please add billing to your OpenRouter account."
            elif response.status_code == 429:
                return "Too many requests. Please wait a moment."
            else:
                return f"API error: {error_detail}"
                
    except requests.exceptions.Timeout:
        logger.error("API request timed out")
        return "AI service is taking too long. Try again."
    except requests.exceptions.ConnectionError:
        logger.error("Connection error")
        return "Cannot connect to AI service. Check internet."
    except Exception as e:
        logger.error(f"Unexpected AI error: {e}")
        return "AI service error. Please try again."
