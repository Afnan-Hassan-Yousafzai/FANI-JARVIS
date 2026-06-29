import ollama
import asyncio
import subprocess
from typing import List, Dict, Any

class OllamaClient:
    """Handles communication with the local Ollama LLM."""

    def __init__(self, model_name: str = "qwen2.5:7b"): 
        self.model_name = model_name
        self.client = ollama.AsyncClient()

    async def wake_up(self):
        """Ensures Ollama is running and preloads the model into memory."""
        print("[AI Engine] Checking Ollama server status...")
        try:
            # Check if server is responding
            await self.client.list()
        except Exception:
            print("[AI Engine] Server is asleep. Waking up Ollama in background...")
            # Windows 11 specific command to run process silently without opening a new CMD window
            subprocess.Popen(
                ["ollama", "serve"], 
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            await asyncio.sleep(4) # Give it a few seconds to boot up

        print(f"[AI Engine] Loading '{self.model_name}' into RAM (This might take a few seconds)...")
        try:
            # Sending a silent dummy request to load the model into memory
            # keep_alive="30m" ensures it stays in RAM for 30 mins even if you don't talk
            await self.client.chat(
                model=self.model_name,
                messages=[{"role": "user", "content": "wake up"}],
                keep_alive="30m"
            )
            print("[AI Engine] Core Online. FANI JARVIS Brain is fully awake!\n")
        except Exception as e:
            print(f"[AI Engine Error] Failed to load model: {e}")

    async def chat(self, messages: List[Dict[str, str]], tools: List[Dict[str, Any]] = None) -> Any:
        """Sends a conversation and available tools to the LLM."""
        try:
            response = await self.client.chat(
                model=self.model_name,
                messages=messages,
                tools=tools,
            )
            return response['message']
            
        except Exception as e:
            print(f"[AI Engine Error] Chat failed: {e}")
            return None