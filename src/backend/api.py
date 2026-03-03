import gc
import asyncio
from workflows.invoice_merger import run_invoice_merger
from llm.translator import translate_notes
from utils.mailer import draft_email_with_apple_mail
from updater.ota_manager import check_for_updates, download_and_install_update
from updater.version import APP_VERSION

class Api:
    """
    The main API bridge exposed to the pywebview frontend.
    All methods here can be called directly from JavaScript via `window.pywebview.api`.
    """
    def __init__(self):
        self.window = None

    def set_window(self, window):
        self.window = window

    def test_connection(self):
        """A simple test method to ensure frontend->backend communication works."""
        return "Connection successful! Backend is ready."

    def force_garbage_collection(self):
        """
        Forces garbage collection immediately.
        Useful to call from frontend after heavy agentic tasks finish,
        to adhere to our strict 8GB RAM constraints.
        """
        gc.collect()
        return "Garbage collection triggered."

    def handle_chat_message(self, text, selected_model):
        """
        Receives a chat message from the UI.
        For now, if it contains 'translate', we'll route it to the translation module.
        Otherwise, we'll just mock a response. 
        """
        print(f"[API] Received chat: {text} | Model: {selected_model}")
        
        try:
            # Very simple mock router for now based on keywords
            text_lower = text.lower()
            
            if "merge" in text_lower:
                result = asyncio.run(run_invoice_merger())
                return f"🤖 I have completed the invoice merge workflow.\n\nResult:\n```\n{result}\n```"
                
            elif "translate" in text_lower:
                # remove the word translate so it doesn't confuse the LLM
                notes = text.replace("translate", "").replace("Translate", "").strip()
                if not notes:
                    return "Please provide the notes you would like me to translate."
                
                result = translate_notes(notes, model_name=selected_model)
                return f"🤖 Here is the parent-friendly translation:\n\n{result}"
                
            else:
                return f"I'm sorry, I don't know how to handle that yet. Try asking me to **merge invoices** or **translate** some notes."
                
        except Exception as e:
            return f"⚠️ Error processing request: {e}"
            

            
    def check_for_app_updates(self):
        """
        Pings GitHub to check if a new version is available.
        """
        print("[API] Checking for OTA updates...")
        is_available, latest_version, download_url = check_for_updates()
        return {
            "update_available": is_available,
            "latest_version": latest_version,
            "current_version": APP_VERSION,
            "download_url": download_url
        }
        
    def get_local_models(self):
        """
        Fetches the list of installed Ollama models from the local API.
        """
        import requests
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            if response.status_code == 200:
                data = response.json()
                models = [model['name'] for model in data.get('models', [])]
                return models
            return []
        except Exception as e:
            print(f"[API] Error fetching local models: {e}")
            return []
