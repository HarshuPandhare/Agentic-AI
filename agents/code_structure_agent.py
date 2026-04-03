"""
Code Structure Agent — Analyzes the folder structure and identifies
main modules, architecture, and project organization.
"""

from agents.base_agent import BaseAgent


class CodeStructureAgent(BaseAgent):
    agent_name = "Code Structure Agent"

    def analyze(self, data: dict) -> dict:
        """
        Analyze repository structure.

        Args:
            data: Must contain:
                - "directory_tree" (str): text tree of the repo
                - "file_list" (list[str]): relative paths of source files

        Returns:
            dict with key "structure_analysis" containing the LLM's analysis.
        """
        self._header("Analyzing project structure")

        tree = data["directory_tree"]
        file_list = "\n".join(data["file_list"])

        prompt = f"""You are an expert software architect. Analyze the following software project structure and provide a detailed analysis.

## Directory Tree
```
{tree}
```

## Source Files
```
{file_list}
```

Please provide a comprehensive analysis covering:

1. **Project Type**: What kind of project is this? (web app, CLI tool, library, API, etc.)
2. **Architecture Pattern**: What architecture pattern does it follow? (MVC, modular, monolithic, microservice, etc.)
3. **Main Entry Points**: Which files are likely the main entry points?
4. **Key Modules**: List the main modules/packages and describe their likely purpose.
5. **Project Organization**: How well is the code organized? Any observations?

Provide your analysis in clear, well-structured sections. Be specific and reference actual file/directory names."""

        analysis = self._ask_llm(prompt)

        return {
            "structure_analysis": analysis,
        }
