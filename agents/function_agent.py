"""
Function Explanation Agent — Reads functions/methods from source code and
explains their purpose, inputs, outputs, and logic. Supports multiple languages.
"""

import re
from typing import List, Dict
from agents.base_agent import BaseAgent
from config import MAX_PROMPT_CHARS


class FunctionAgent(BaseAgent):
    agent_name = "Function Explanation Agent"

    def analyze(self, data: dict) -> dict:
        """
        Analyze functions across all source files.

        Args:
            data: Must contain:
                - "files" (list[FileInfo]): source files with content loaded

        Returns:
            dict with key "function_analysis" containing per-file function docs.
        """
        self._header("Analyzing functions and classes")

        files = data["files"]
        all_analyses: Dict[str, str] = {}

        for f in files:
            functions = self._extract_function_signatures(f.content, f.extension)
            classes = self._extract_class_names(f.content, f.extension)

            if not functions and not classes:
                # Still analyze the file if it has substantial code
                if len(f.content.strip().splitlines()) < 5:
                    continue

            func_count = len(functions)
            class_count = len(classes)
            print(f"  📄 {f.relative_path}  ({func_count} functions, {class_count} classes)")

            # Build prompt with the full source code for context
            source_preview = f.content
            if len(source_preview) > MAX_PROMPT_CHARS - 2000:
                source_preview = source_preview[: MAX_PROMPT_CHARS - 2000] + "\n// ... truncated ..."

            prompt = f"""You are an expert software developer writing documentation. Analyze the following source file and document its contents.

## File: {f.relative_path}

```
{source_preview}
```

Please provide clear documentation for each function, method, and class/struct in this file:

For each **function/method**, provide:
- **Purpose**: What does it do?
- **Parameters**: Describe each parameter and its expected type
- **Returns**: What does it return?
- **Logic Summary**: Brief explanation of the core logic (2-3 sentences)

For each **class/struct**, provide:
- **Purpose**: What does it represent?
- **Key Methods**: Brief description of important methods
- **Attributes/Fields**: Notable attributes or fields

Format the output clearly with headers for each function/class."""

            analysis = self._ask_llm(prompt)
            all_analyses[f.relative_path] = analysis

        return {
            "function_analysis": all_analyses,
        }

    @staticmethod
    def _extract_function_signatures(source: str, extension: str) -> List[str]:
        """Extract function/method definitions from source code for any language."""
        patterns = {
            ".py":    r"^(?:\s*)def\s+(\w+)\s*\(",
            ".c":     r"^\w[\w\s\*]+\s+(\w+)\s*\([^)]*\)\s*\{",
            ".h":     r"^\w[\w\s\*]+\s+(\w+)\s*\([^)]*\)\s*;",
            ".cpp":   r"^\w[\w\s\*:]+\s+(\w+)\s*\([^)]*\)\s*\{?",
            ".hpp":   r"^\w[\w\s\*:]+\s+(\w+)\s*\([^)]*\)\s*[{;]",
            ".java":  r"(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+(\w+)\s*\(",
            ".js":    r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(|(\w+)\s*\([^)]*\)\s*\{)",
            ".ts":    r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(|(\w+)\s*\([^)]*\)\s*[:{])",
            ".go":    r"^func\s+(?:\([^)]+\)\s+)?(\w+)\s*\(",
            ".rs":    r"^\s*(?:pub\s+)?fn\s+(\w+)\s*[<(]",
            ".cs":    r"(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+(\w+)\s*\(",
            ".rb":    r"^\s*def\s+(\w+)",
            ".php":   r"(?:public|private|protected|static|\s)*function\s+(\w+)\s*\(",
            ".kt":    r"^\s*(?:fun|private\s+fun|public\s+fun)\s+(\w+)\s*[<(]",
            ".swift": r"^\s*(?:func|private\s+func|public\s+func)\s+(\w+)\s*[<(]",
        }

        pattern = patterns.get(extension)
        if not pattern:
            return []

        matches = re.findall(pattern, source, re.MULTILINE)
        # Flatten tuples from JS/TS patterns with multiple capture groups
        if isinstance(matches, list) and matches and isinstance(matches[0], tuple):
            return [m for group in matches for m in group if m]
        return matches

    @staticmethod
    def _extract_class_names(source: str, extension: str) -> List[str]:
        """Extract class/struct definitions from source code for any language."""
        patterns = {
            ".py":    r"^class\s+(\w+)\s*[\(:]",
            ".java":  r"(?:public|private|protected|\s)*class\s+(\w+)",
            ".js":    r"class\s+(\w+)",
            ".ts":    r"(?:export\s+)?class\s+(\w+)",
            ".cpp":   r"(?:class|struct)\s+(\w+)",
            ".hpp":   r"(?:class|struct)\s+(\w+)",
            ".cs":    r"(?:public|private|internal|\s)*class\s+(\w+)",
            ".c":     r"(?:typedef\s+)?struct\s+(\w+)",
            ".h":     r"(?:typedef\s+)?struct\s+(\w+)",
            ".go":    r"type\s+(\w+)\s+struct",
            ".rs":    r"(?:pub\s+)?struct\s+(\w+)",
            ".kt":    r"(?:data\s+)?class\s+(\w+)",
            ".swift": r"(?:class|struct)\s+(\w+)",
            ".rb":    r"class\s+(\w+)",
            ".php":   r"class\s+(\w+)",
        }

        pattern = patterns.get(extension)
        if not pattern:
            return []
        return re.findall(pattern, source, re.MULTILINE)
