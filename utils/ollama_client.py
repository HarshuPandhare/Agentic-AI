"""
Ollama API Client — Wrapper for communicating with the local Ollama server.
Sends prompts to Llama 3 and returns generated responses.
"""

import requests
import json
import sys

from config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT


class OllamaClient:
    """Lightweight client for the Ollama REST API."""

    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.generate_url = f"{self.base_url}/api/generate"

    # ── public ───────────────────────────────────────────────────────────────

    def generate(self, prompt: str, temperature: float = 0.3) -> str:
        """
        Send a prompt to Ollama and return the full response text.

        Args:
            prompt: The prompt string to send.
            temperature: Sampling temperature (lower = more deterministic).

        Returns:
            The generated text as a single string.
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "temperature": temperature,
            },
        }

        try:
            response = requests.post(
                self.generate_url,
                json=payload,
                stream=True,
                timeout=OLLAMA_TIMEOUT,
            )
            response.raise_for_status()

            full_text = []
            for line in response.iter_lines(decode_unicode=True):
                if line:
                    chunk = json.loads(line)
                    token = chunk.get("response", "")
                    full_text.append(token)
                    # Print progress dot
                    print(".", end="", flush=True)
                    if chunk.get("done", False):
                        break

            print()  # newline after dots
            return "".join(full_text).strip()

        except requests.exceptions.ConnectionError:
            print("\n[ERROR] Cannot connect to Ollama. Is it running?")
            print("        Start it with: ollama serve")
            print(f"        Expected URL : {self.base_url}")
            sys.exit(1)

        except requests.exceptions.Timeout:
            print(f"\n[ERROR] Ollama request timed out after {OLLAMA_TIMEOUT}s.")
            print("        The model may be loading. Try again in a moment.")
            sys.exit(1)

        except Exception as e:
            print(f"\n[ERROR] Ollama request failed: {e}")
            sys.exit(1)

    def is_available(self) -> bool:
        """Check whether the Ollama server is reachable."""
        try:
            r = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return r.status_code == 200
        except Exception:
            return False
