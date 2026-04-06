![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-black?style=for-the-badge&logo=ai&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-Code-orange?style=for-the-badge&logo=anthropic&logoColor=white)
![Stars](https://img.shields.io/github/stars/HarshuPandhare/yolov8-opencv-computer-vision-system)
# 🤖 AI Codebase Understanding System

A multi-agent AI system that analyzes GitHub repositories and automatically generates comprehensive developer documentation, exported as a professional PDF.

Powered by **Ollama** + **Llama 3** running locally — no API keys, no rate limits, works offline.

---

## 🏗️ Architecture

```
GitHub Repo URL → Clone → Read Source Files → AI Agents → Documentation → PDF
```

### Agents

| Agent | Role |
|-------|------|
| **Code Structure Agent** | Analyzes folder structure, identifies modules, architecture patterns, and entry points |
| **Dependency Mapping Agent** | Detects imports, maps internal/external dependencies, identifies relationships |
| **Function Explanation Agent** | Documents functions and classes — purpose, parameters, returns, logic |
| **Documentation Generator Agent** | Synthesizes all analyses into a cohesive developer guide |

---

## 📋 Prerequisites

1. **Python 3.8+**
2. **Git** installed and available in PATH
3. **Ollama** installed and running locally
   - Install: [https://ollama.com/download](https://ollama.com/download)
   - Pull the model: `ollama pull llama3`
   - Start the server: `ollama serve`

---

## 🚀 Setup & Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Make sure Ollama is running with Llama 3
ollama serve          # in a separate terminal
ollama pull llama3    # if not already pulled
```

---

## 💻 Usage

```bash
# Basic usage — analyzes a GitHub repo and generates PDF
python main.py --repo https://github.com/owner/repo

# Custom output filename
python main.py --repo https://github.com/owner/repo --output my_docs.pdf
```

The generated PDF will be saved in the `output_docs/` directory.

---

## 📂 Project Structure

```
├── main.py                        # CLI entry point & pipeline orchestrator
├── config.py                      # Configuration constants
├── requirements.txt               # Python dependencies
│
├── agents/
│   ├── base_agent.py              # Abstract base agent with LLM integration
│   ├── code_structure_agent.py    # Agent 1: Project structure analysis
│   ├── dependency_agent.py        # Agent 2: Dependency mapping
│   ├── function_agent.py          # Agent 3: Function documentation
│   └── documentation_agent.py     # Agent 4: Documentation synthesis
│
├── utils/
│   ├── ollama_client.py           # Ollama REST API client
│   ├── repo_cloner.py            # GitPython repo cloning
│   └── file_reader.py            # Source file discovery & reading
│
├── output/
│   └── pdf_generator.py          # ReportLab PDF generation
│
├── cloned_repos/                  # (auto-created) Cloned repositories
└── output_docs/                   # (auto-created) Generated PDFs
```

---

## ⚙️ Configuration

Edit `config.py` to customize:

- **`OLLAMA_MODEL`** — Change the LLM model (default: `llama3`)
- **`SUPPORTED_EXTENSIONS`** — Add file extensions to analyze
- **`MAX_FILE_SIZE`** — Maximum file size to analyze (default: 50KB)
- **`SKIP_DIRECTORIES`** — Directories to ignore during scanning

---

## 📄 Output

The system generates a professional PDF containing:

- 📘 **Project Overview** — What the project does and key features
- 🏛️ **Architecture** — Design patterns and data flow
- 📦 **Module Reference** — Per-module documentation
- 🔧 **Key Functions & Classes** — Detailed function documentation
- 📚 **Dependencies** — External libraries and their purposes
- 🛠️ **Setup & Installation** — How to set up the project
- ▶️ **How to Run** — Execution instructions
- ⚙️ **Configuration** — Configuration options

---
## Actual Generated File  from repo - https://github.com/HarshuPandhare/DogSafetyDevice
![Object Detection 1](readData/one.png)
---
![Object Detection 1](readData/three.png)


## 🧰 Tech Stack

| Technology | Purpose |
|-----------|---------|
| Python | Core language |
| Ollama | Local LLM server |
| Llama 3 | AI model for code analysis |
| GitPython | Repository cloning |
| ReportLab | PDF generation |
