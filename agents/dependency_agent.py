"""
Dependency Mapping Agent — Detects imports and maps relationships
between files and external libraries. Supports multiple languages.
"""

import re
from typing import List, Dict
from agents.base_agent import BaseAgent


class DependencyAgent(BaseAgent):
    agent_name = "Dependency Mapping Agent"

    def analyze(self, data: dict) -> dict:
        """
        Analyze dependencies across the project.

        Args:
            data: Must contain:
                - "files" (list[FileInfo]): source files with content loaded

        Returns:
            dict with key "dependency_analysis" containing the LLM's analysis.
        """
        self._header("Mapping dependencies and imports")

        files = data["files"]

        # ── Step 1: Extract imports with regex (pre-processing) ──────────
        import_map: Dict[str, List[str]] = {}
        all_imports: set = set()

        for f in files:
            imports = self._extract_imports(f.content, f.extension)
            if imports:
                import_map[f.relative_path] = imports
                all_imports.update(imports)

        # ── Step 2: Build a concise summary for the LLM ─────────────────
        import_summary_lines = []
        for filepath, imports in import_map.items():
            import_summary_lines.append(f"\n### {filepath}")
            for imp in imports:
                import_summary_lines.append(f"  - {imp}")

        import_summary = "\n".join(import_summary_lines)

        prompt = f"""You are an expert software developer. Analyze the following import/include statements collected from a software project.

## Imports by File
{import_summary}

Please provide a comprehensive dependency analysis covering:

1. **External Dependencies**: List all third-party packages/libraries used. For each, briefly explain what the library does.
2. **Standard Library Usage**: List the standard library modules/headers used.
3. **Internal Dependencies**: How do the project's own modules depend on each other? Describe the dependency flow.
4. **Dependency Graph Summary**: Describe the high-level dependency relationships between the main modules.
5. **Potential Issues**: Any circular dependencies, unused imports, or concerning patterns?

Be specific and reference actual file names and import statements."""

        analysis = self._ask_llm(prompt)

        return {
            "dependency_analysis": analysis,
            "raw_imports": import_map,
        }

    @staticmethod
    def _extract_imports(source_code: str, extension: str) -> List[str]:
        """Extract import/include statements from source code for any language."""
        imports = []
        for line in source_code.splitlines():
            stripped = line.strip()
            # Skip empty lines and pure comments
            if not stripped:
                continue

            # Python: import X / from X import Y
            if extension == ".py":
                if stripped.startswith("import ") or stripped.startswith("from "):
                    if not stripped.startswith("#"):
                        imports.append(stripped)

            # C/C++: #include <X> / #include "X"
            elif extension in (".c", ".h", ".cpp", ".hpp"):
                if stripped.startswith("#include"):
                    imports.append(stripped)

            # Java: import X;
            elif extension == ".java":
                if stripped.startswith("import "):
                    imports.append(stripped.rstrip(";"))

            # JavaScript/TypeScript: import / require
            elif extension in (".js", ".ts"):
                if stripped.startswith("import ") or "require(" in stripped:
                    imports.append(stripped)

            # Go: import "X" or inside import block
            elif extension == ".go":
                if stripped.startswith("import ") or stripped.startswith('"'):
                    imports.append(stripped)

            # Rust: use X;
            elif extension == ".rs":
                if stripped.startswith("use "):
                    imports.append(stripped.rstrip(";"))

            # C#: using X;
            elif extension == ".cs":
                if stripped.startswith("using ") and not stripped.startswith("using ("):
                    imports.append(stripped.rstrip(";"))

            # Ruby: require / require_relative
            elif extension == ".rb":
                if stripped.startswith("require ") or stripped.startswith("require_relative "):
                    imports.append(stripped)

            # PHP: use / require / include
            elif extension == ".php":
                if stripped.startswith("use ") or stripped.startswith("require") or stripped.startswith("include"):
                    imports.append(stripped)

            # Kotlin: import X
            elif extension == ".kt":
                if stripped.startswith("import "):
                    imports.append(stripped)

            # Swift: import X
            elif extension == ".swift":
                if stripped.startswith("import "):
                    imports.append(stripped)

        return imports
