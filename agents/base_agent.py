"""
Base Agent — Abstract base class for all analysis agents.
Provides shared Ollama client access and common utilities.
"""

from abc import ABC, abstractmethod
from utils.ollama_client import OllamaClient
from config import MAX_PROMPT_CHARS


class BaseAgent(ABC):
    """Abstract base for every analysis agent."""

    agent_name: str = "BaseAgent"

    def __init__(self, ollama_client: OllamaClient):
        self.llm = ollama_client

    @abstractmethod
    def analyze(self, data: dict) -> dict:
        """
        Run the agent's analysis.

        Args:
            data: Input data dict (contents vary per agent).

        Returns:
            A dict containing the agent's analysis results.
        """
        ...

    def _ask_llm(self, prompt: str) -> str:
        """Send a prompt to the LLM and return the response."""
        # Truncate if too long
        if len(prompt) > MAX_PROMPT_CHARS:
            prompt = prompt[:MAX_PROMPT_CHARS] + "\n\n[... truncated for length ...]"
        return self.llm.generate(prompt)

    def _header(self, message: str) -> None:
        """Print a formatted section header."""
        bar = "─" * 60
        print(f"\n{bar}")
        print(f"  🤖  {self.agent_name}: {message}")
        print(bar)
