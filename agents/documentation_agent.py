"""
Documentation Generator Agent — Synthesizes outputs from all other agents
into a cohesive developer documentation document.
"""

from agents.base_agent import BaseAgent


class DocumentationAgent(BaseAgent):
    agent_name = "Documentation Generator Agent"

    def analyze(self, data: dict) -> dict:
        """
        Generate comprehensive developer documentation.

        Args:
            data: Must contain:
                - "repo_name" (str): name of the repository
                - "repo_url" (str): GitHub URL
                - "structure_analysis" (str): output from Code Structure Agent
                - "dependency_analysis" (str): output from Dependency Agent
                - "function_analysis" (dict): output from Function Agent

        Returns:
            dict with key "documentation" containing the full doc text.
        """
        self._header("Generating developer documentation")

        repo_name = data["repo_name"]
        repo_url = data["repo_url"]
        structure = data["structure_analysis"]
        dependencies = data["dependency_analysis"]
        functions = data["function_analysis"]

        # Build function section from per-file analyses
        function_docs_parts = []
        for filepath, analysis in functions.items():
            function_docs_parts.append(f"### File: {filepath}\n\n{analysis}")
        function_docs = "\n\n".join(function_docs_parts) if function_docs_parts else "No functions documented."

        # Truncate sections if needed to fit prompt
        max_section = 3000
        if len(structure) > max_section:
            structure = structure[:max_section] + "\n[...truncated...]"
        if len(dependencies) > max_section:
            dependencies = dependencies[:max_section] + "\n[...truncated...]"
        if len(function_docs) > max_section:
            function_docs = function_docs[:max_section] + "\n[...truncated...]"

        prompt = f"""You are a senior technical writer creating developer documentation. Using the analysis below, write a comprehensive, professional developer guide for the project "{repo_name}".

## Project Analysis

### Architecture & Structure
{structure}

### Dependencies
{dependencies}

### Functions & Classes
{function_docs}

---

Now write a COMPLETE developer documentation document with these sections:

1. **Project Overview** — What the project does, its purpose, and key features.
2. **Architecture** — How the project is organized, design patterns used, and data flow.
3. **Module Reference** — Description of each major module/package and its responsibility.
4. **Key Functions & Classes** — Most important functions and classes with their documentation.
5. **Dependencies** — External libraries used and why.
6. **Setup & Installation** — Step-by-step instructions to set up the project (infer from the structure).
7. **How to Run** — Instructions for running the project.
8. **Configuration** — Any configuration files or environment variables.

Write in a professional, clear tone suitable for developers joining the project. Use markdown-style formatting with headers, bullet points, and code references. The documentation should be thorough and practical."""

        documentation = self._ask_llm(prompt)

        # Prepend a header
        full_doc = f"""# Developer Documentation: {repo_name}

**Repository**: {repo_url}

---

{documentation}
"""
        return {
            "documentation": full_doc,
        }
