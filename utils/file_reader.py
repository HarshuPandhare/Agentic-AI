"""
File Reader — Recursively discovers and reads source files from a cloned repository.
"""

import os
from dataclasses import dataclass, field
from typing import List

from config import SUPPORTED_EXTENSIONS, SKIP_DIRECTORIES, SKIP_FILES, MAX_FILE_SIZE


@dataclass
class FileInfo:
    """Represents a single source file and its contents."""
    relative_path: str
    absolute_path: str
    extension: str
    content: str
    size: int


def build_directory_tree(repo_path: str, prefix: str = "", max_depth: int = 5, _depth: int = 0) -> str:
    """
    Build a text-based directory tree representation (like the `tree` command).

    Args:
        repo_path: Root directory to scan.
        prefix: Prefix string for indentation (used in recursion).
        max_depth: Maximum depth of recursion.

    Returns:
        A multi-line string representing the directory tree.
    """
    if _depth >= max_depth:
        return ""

    lines = []
    try:
        entries = sorted(os.listdir(repo_path))
    except PermissionError:
        return ""

    # Separate dirs and files
    dirs = [e for e in entries if os.path.isdir(os.path.join(repo_path, e)) and e not in SKIP_DIRECTORIES and not e.startswith(".")]
    files = [e for e in entries if os.path.isfile(os.path.join(repo_path, e)) and not e.startswith(".")]

    for i, d in enumerate(dirs):
        connector = "├── " if (i < len(dirs) - 1 or files) else "└── "
        lines.append(f"{prefix}{connector}{d}/")
        extension = "│   " if (i < len(dirs) - 1 or files) else "    "
        subtree = build_directory_tree(
            os.path.join(repo_path, d),
            prefix=prefix + extension,
            max_depth=max_depth,
            _depth=_depth + 1,
        )
        if subtree:
            lines.append(subtree)

    for i, f in enumerate(files):
        connector = "├── " if i < len(files) - 1 else "└── "
        lines.append(f"{prefix}{connector}{f}")

    return "\n".join(lines)


def discover_files(repo_path: str) -> List[FileInfo]:
    """
    Walk the repository directory and collect all supported source files.

    Args:
        repo_path: Path to the cloned repository root.

    Returns:
        List of FileInfo objects with file content loaded.
    """
    files: List[FileInfo] = []

    for root, dirs, filenames in os.walk(repo_path):
        # Filter out skipped directories in-place so os.walk doesn't descend
        dirs[:] = [
            d for d in dirs
            if d not in SKIP_DIRECTORIES and not d.startswith(".")
        ]

        for filename in filenames:
            if filename in SKIP_FILES:
                continue

            ext = os.path.splitext(filename)[1].lower()
            if ext not in SUPPORTED_EXTENSIONS:
                continue

            abs_path = os.path.join(root, filename)
            file_size = os.path.getsize(abs_path)

            if file_size > MAX_FILE_SIZE:
                continue
            if file_size == 0:
                continue

            try:
                with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except Exception:
                continue

            rel_path = os.path.relpath(abs_path, repo_path)
            files.append(FileInfo(
                relative_path=rel_path,
                absolute_path=abs_path,
                extension=ext,
                content=content,
                size=file_size,
            ))

    print(f"[INFO] Discovered {len(files)} source file(s)")
    return files
