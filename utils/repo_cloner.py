"""
Repository Cloner — Uses GitPython to clone GitHub repositories locally.
"""

import os
import stat
import shutil
import re

from git import Repo, GitCommandError

from config import CLONE_DIR


def _remove_readonly(func, path, _excinfo):
    """Handle read-only files on Windows (e.g., .git pack files)."""
    os.chmod(path, stat.S_IWRITE)
    func(path)


def validate_github_url(url: str) -> bool:
    """Check if the URL looks like a valid GitHub repository URL."""
    pattern = r"^https?://github\.com/[\w\-\.]+/[\w\-\.]+(?:\.git)?$"
    return bool(re.match(pattern, url.strip()))


def extract_repo_name(url: str) -> str:
    """Extract the repository name from a GitHub URL."""
    name = url.rstrip("/").split("/")[-1]
    if name.endswith(".git"):
        name = name[:-4]
    return name


def clone_repository(url: str) -> str:
    """
    Clone a GitHub repository into the local cloned_repos directory.

    Args:
        url: GitHub repository URL.

    Returns:
        The absolute path to the cloned repository.
    """
    url = url.strip()

    if not validate_github_url(url):
        raise ValueError(
            f"Invalid GitHub URL: {url}\n"
            "Expected format: https://github.com/<owner>/<repo>"
        )

    repo_name = extract_repo_name(url)
    dest_path = os.path.join(CLONE_DIR, repo_name)

    # Ensure the parent directory exists
    os.makedirs(CLONE_DIR, exist_ok=True)

    # If the repo folder already exists, remove it for a fresh clone
    if os.path.exists(dest_path):
        print(f"[INFO] Removing existing clone at {dest_path}")
        shutil.rmtree(dest_path, onerror=_remove_readonly)

    print(f"[INFO] Cloning {url}")
    print(f"       → {dest_path}")

    try:
        Repo.clone_from(url, dest_path, depth=1)  # shallow clone for speed
        print("[INFO] Clone complete ✓")
        return dest_path
    except GitCommandError as e:
        raise RuntimeError(f"Failed to clone repository: {e}")
