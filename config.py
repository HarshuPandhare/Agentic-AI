"""
Configuration constants for the AI Codebase Understanding System.
"""

import os

# ─── Ollama Configuration ───────────────────────────────────────────────────────
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3"
OLLAMA_TIMEOUT = 120  # seconds per request

# ─── Repository Configuration ───────────────────────────────────────────────────
CLONE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cloned_repos")

# Supported file extensions for analysis
SUPPORTED_EXTENSIONS = {
    ".py",    # Python
    ".c",     # C
    ".h",     # C/C++ headers
    ".cpp",   # C++
    ".hpp",   # C++ headers
    ".java",  # Java
    ".js",    # JavaScript
    ".ts",    # TypeScript
    ".go",    # Go
    ".rs",    # Rust
    ".rb",    # Ruby
    ".php",   # PHP
    ".cs",    # C#
    ".swift", # Swift
    ".kt",    # Kotlin
    ".r",     # R
    ".m",     # Objective-C / MATLAB
    ".sh",    # Shell scripts
    ".bat",   # Batch scripts
}

# Directories to skip during file scanning
SKIP_DIRECTORIES = {
    "__pycache__",
    ".git",
    ".github",
    ".vscode",
    ".idea",
    "node_modules",
    "venv",
    ".venv",
    "env",
    ".env",
    ".tox",
    ".eggs",
    "dist",
    "build",
    "egg-info",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
}

# Files to skip
SKIP_FILES = {
    "__init__.py",
}

# Maximum file size to analyze (in bytes) — skip very large files
MAX_FILE_SIZE = 50_000  # ~50 KB

# ─── Output Configuration ───────────────────────────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output_docs")
DEFAULT_PDF_NAME = "developer_documentation.pdf"

# ─── Prompt Limits ──────────────────────────────────────────────────────────────
MAX_PROMPT_CHARS = 12_000  # max characters to send in a single prompt
