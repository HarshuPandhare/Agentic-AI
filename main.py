"""
AI Codebase Understanding System — Main Entry Point

Pipeline:
  GitHub Repo URL → Clone → Read Files → Agents Analyze → Documentation → PDF

Usage:
  python main.py --repo https://github.com/owner/repo
  python main.py --repo https://github.com/owner/repo --output my_docs.pdf
"""

import argparse
import os
import sys
import time

from config import OUTPUT_DIR
from utils.repo_cloner import clone_repository, extract_repo_name
from utils.file_reader import discover_files, build_directory_tree
from utils.ollama_client import OllamaClient
from agents.code_structure_agent import CodeStructureAgent
from agents.dependency_agent import DependencyAgent
from agents.function_agent import FunctionAgent
from agents.documentation_agent import DocumentationAgent
from output.pdf_generator import generate_pdf


# ─── Pretty Printing ────────────────────────────────────────────────────────────
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
BOLD = "\033[1m"
RESET = "\033[0m"


def banner():
    print(f"""
{BLUE}{BOLD}
    ╔══════════════════════════════════════════════════════════════╗
    ║        🤖  AI Codebase Understanding System  🤖            ║
    ║   Multi-Agent Documentation Generator powered by Llama 3   ║
    ╚══════════════════════════════════════════════════════════════╝
{RESET}""")


def step(number, message):
    print(f"\n{YELLOW}{BOLD}  [{number}/6]{RESET} {BOLD}{message}{RESET}")


def success(message):
    print(f"{GREEN}{BOLD}  ✓ {message}{RESET}")


def error(message):
    print(f"{RED}{BOLD}  ✗ {message}{RESET}")


# ─── Main Pipeline ──────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="AI Codebase Understanding System — Analyze a GitHub repo and generate developer docs.",
    )
    parser.add_argument(
        "--repo",
        required=True,
        help="GitHub repository URL (e.g., https://github.com/owner/repo)",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output PDF filename (default: developer_documentation.pdf)",
    )
    args = parser.parse_args()

    banner()
    start_time = time.time()

    repo_url = args.repo
    repo_name = extract_repo_name(repo_url)

    # ── Step 1: Check Ollama ─────────────────────────────────────────────
    step(1, "Checking Ollama connection")
    client = OllamaClient()
    if not client.is_available():
        error("Cannot connect to Ollama!")
        print("    Make sure Ollama is running:  ollama serve")
        print("    And the model is pulled:      ollama pull llama3")
        sys.exit(1)
    success("Ollama is running")

    # ── Step 2: Clone Repository ─────────────────────────────────────────
    step(2, f"Cloning repository: {repo_name}")
    try:
        repo_path = clone_repository(repo_url)
        success(f"Cloned to {repo_path}")
    except Exception as e:
        error(f"Clone failed: {e}")
        sys.exit(1)

    # ── Step 3: Discover & Read Files ────────────────────────────────────
    step(3, "Discovering source files")
    files = discover_files(repo_path)
    if not files:
        error("No supported source files found in the repository!")
        sys.exit(1)

    tree = build_directory_tree(repo_path)
    file_list = [f.relative_path for f in files]
    success(f"Found {len(files)} Python file(s)")
    print(f"\n  Directory tree:\n")
    for line in tree.split("\n")[:30]:
        print(f"    {line}")
    if tree.count("\n") > 30:
        print("    ... (truncated)")

    # ── Step 4: Run Analysis Agents ──────────────────────────────────────
    step(4, "Running AI analysis agents")

    # Agent 1: Code Structure
    structure_agent = CodeStructureAgent(client)
    structure_result = structure_agent.analyze({
        "directory_tree": tree,
        "file_list": file_list,
    })

    # Agent 2: Dependency Mapping
    dependency_agent = DependencyAgent(client)
    dependency_result = dependency_agent.analyze({
        "files": files,
    })

    # Agent 3: Function Explanation
    function_agent = FunctionAgent(client)
    function_result = function_agent.analyze({
        "files": files,
    })

    success("All analysis agents complete")

    # ── Step 5: Generate Documentation ───────────────────────────────────
    step(5, "Generating comprehensive documentation")

    doc_agent = DocumentationAgent(client)
    doc_result = doc_agent.analyze({
        "repo_name": repo_name,
        "repo_url": repo_url,
        "structure_analysis": structure_result["structure_analysis"],
        "dependency_analysis": dependency_result["dependency_analysis"],
        "function_analysis": function_result["function_analysis"],
    })

    success("Documentation generated")

    # ── Step 6: Export PDF ───────────────────────────────────────────────
    step(6, "Exporting PDF")

    output_path = args.output
    if output_path and not os.path.isabs(output_path):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        output_path = os.path.join(OUTPUT_DIR, output_path)

    pdf_path = generate_pdf(
        documentation=doc_result["documentation"],
        repo_name=repo_name,
        repo_url=repo_url,
        output_path=output_path,
    )

    success(f"PDF saved to: {pdf_path}")

    # ── Done ─────────────────────────────────────────────────────────────
    elapsed = time.time() - start_time
    print(f"\n{GREEN}{BOLD}")
    print(f"  ══════════════════════════════════════════════════════")
    print(f"   🎉  Documentation generated successfully!")
    print(f"   📄  Output: {pdf_path}")
    print(f"   ⏱️   Time:   {elapsed:.1f} seconds")
    print(f"  ══════════════════════════════════════════════════════")
    print(f"{RESET}")


if __name__ == "__main__":
    main()
