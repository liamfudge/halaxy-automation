import requests
import json
import gc

from backend.memory import collect

# Using Llama 3.2 3B or Qwen 2.5 local model via ollama default port
OLLAMA_URL = "http://localhost:11434/api/generate"
# You might want to allow this to be configurable later
MODEL_NAME = "llama3.2" 

SYSTEM_PROMPT = """You are an expert translator for a Speech Pathologist named Emma. 
You will be provided with raw, technical clinical notes intended for NDIS or medical records.
Your job is to translate these notes into a warm, friendly, simple, and encouraging summary 
intended directly for the parents of the child who received the therapy.

Write in a highly accessible tone. Avoid clinical jargon. 
Start with a friendly greeting (e.g. "Hi there," or "Hello,").
Format it cleanly, taking out any unnecessary technical metrics unless they represent a core celebration of progress.
Be concise.
"""

def translate_notes(clinical_notes: str, model_name: str = MODEL_NAME) -> str:
    """
    Sends the raw clinical notes to the local Ollama instance and returns the parent-friendly translation.
    Triggers explicit garbage collection before and after to keep RAM usage strictly managed.
    """
    
    print("[LLM] Triggering pre-generation memory cleanup...")
    collect()
    
    prompt = f"Clinical Notes:\n{clinical_notes}\n\nPlease translate this into a parent-friendly summary."
    
    payload = {
        "model": model_name,
        "prompt": prompt,
        "system": SYSTEM_PROMPT,
        "stream": False,  # For now, wait for the full response to keep things simple
    }
    
    print(f"[LLM] Sending request to local Ollama ({model_name})...")
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        
        result_json = response.json()
        translated_text = result_json.get("response", "")
        
        print("[LLM] Translation received successfully.")
        
        return translated_text.strip()
        
    except requests.exceptions.RequestException as e:
        error_msg = f"Failed to connect to local Ollama instance. Is Ollama running? Error: {e}"
        print(f"[LLM Error] {error_msg}")
        return error_msg
        
    finally:
        print("[LLM] Triggering post-generation memory cleanup...")
        collect()
