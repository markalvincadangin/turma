# Turma 🚀

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](https://GitHub.com/markalvincadangin/turma/graphs/commit-activity)

I don’t want another simple AI coding wrapper. I want to build a real, high-functioning software engineering department that lives on my machine. 

Based on research, software development is a **socio-technical system**—it fails when individual developers work in isolation, and it succeeds when there is a tight "coordination fit" between roles, responsibilities, and communication. This project applies these exact organizational principles to AI agents.

---

## 🌟 The Vision & Core Features

```mermaid
graph TD
    classDef user fill:#2d3436,stroke:#74b9ff,stroke-width:2px,color:#fff;
    classDef ide fill:#0984e3,stroke:#74b9ff,stroke-width:2px,color:#fff;
    classDef mcp fill:#6c5ce7,stroke:#a29bfe,stroke-width:2px,color:#fff;
    classDef turma fill:#d63031,stroke:#fab1a0,stroke-width:2px,color:#fff;
    classDef local fill:#00b894,stroke:#55efc4,stroke-width:2px,color:#2d3436;
    classDef cloud fill:#fdcb6e,stroke:#ffeaa7,stroke-width:2px,color:#2d3436;

    User(["👤 You (The CEO)"]):::user
    
    subgraph FrontEnd ["J.A.R.V.I.S. Front-end"]
        IDE["💻 IDE Chat AI (Antigravity / Cursor)"]:::ide
    end
    
    subgraph Bridge ["The Bridge"]
        MCP(("🔌 MCP Server")):::mcp
        CLI["🖥️ CLI Terminal"]:::mcp
    end
    
    subgraph Backend ["The Iron Legion (Turma Backend)"]
        Manager{"🤖 Crew Manager"}:::turma
        LocalSquad["🏗️ Architect, 💻 Developers, 🧪 QA Tester"]:::local
        Cloud["☁️ OpenRouter API (DeepSeek / Claude)"]:::cloud
    end

    User -->|"Chats"| IDE
    User -->|"Types"| CLI
    
    IDE -->|"Calls Tools"| MCP
    MCP -->|"Spawns"| Manager
    CLI -->|"Spawns"| Manager
    
    Manager -->|"Default Workflow"| Cloud
    Manager -->|"Delegates Tasks"| LocalSquad
    
    Manager == "100% Offline Mode (--local)" ==> LocalSquad
```

### 1. You are the CEO, not the developer.
You sit at the top of the hierarchy. You don't write specifications or translate API contracts. You simply:
*   Pass your raw ideas to an **AI Manager** who understands your intent.
*   Let that Manager orchestrate, delegate, and review the work of specialized agents below it.
*   Provide feedback in an interactive **"CEO Review Loop"** until you approve the code.

### 2. Specialized roles with strict boundaries.
A single LLM fails when asked to do everything at once. `turma` uses CrewAI to coordinate:
*   **🔍 The Researcher:** Checks the web and fact-checks APIs first.
*   **🏗️ The Architect:** Designs the blueprint and defines strict contracts.
*   **💻 The Developers:** Write backend and frontend code to match those contracts exactly.
*   **🧪 The SDET & QA:** Reviews code and writes tests to break the application.
*   **🧹 The Workspace Manager:** Cleans bloatware, enforces folder structures, and deletes temporary files.
*   **🚀 The Release Manager:** Automatically manages Git branches, commits with Conventional Commits, and preps Pull Requests.

### 3. The "Iron Man" Synergy: Your IDE is J.A.R.V.I.S., Turma is the Iron Legion
Turma does not have a clunky standalone chat app. Instead, it uses the **Model Context Protocol (MCP)** to plug directly into premium IDEs like Cursor or Antigravity:
*   **The IDE AI (Gemini/Claude)** acts as your conversational front-end. It reads your codebase, brainstorms with you, and understands your intent.
*   **Turma (The MCP Backend)** handles the heavy lifting. When you tell your IDE to "Plan this feature", the IDE delegates the task to Turma, which spins up your local AI squad to do the research and architectural planning in the background.

### 4. The Reality: Free Credit Management & Local Fallbacks
Daily workflows rely on premium IDE models, but credits run out quickly. This project uses a **hybrid engine**:
*   **Cloud Manager:** By default, the Turma Manager runs on OpenRouter (`deepseek-chat`) for high-context orchestration.
*   **100% Offline Fallback:** If you run out of OpenRouter or IDE credits, you can use the `--local` flag in the CLI (or the `run_full_pipeline_local` MCP tool) to force *every single agent* in the squad to run on your **local Ollama instance (`qwen2.5-coder:7b`)**. It costs absolutely nothing, has no rate limits, and keeps your momentum going!

---

## 🛠️ Setup & Installation

We built a "Grandma Simple" CLI wizard to handle the setup for you. 

### System Requirements
*   **OS**: Linux, macOS, or Windows (WSL2 Ubuntu recommended).
*   **GPU**: 6GB+ VRAM NVIDIA GPU (RTX 3050/4050 or higher) for local execution.
*   **Python**: Version 3.10 to 3.13.

### 1. Install the CLI
```bash
git clone https://github.com/markalvincadangin/turma.git
cd turma
python -m venv venv
source venv/bin/activate
pip install -e .
```

### 2. Run the Setup Wizard
```bash
turma init
```
This interactive wizard will:
1. Securely save your OpenRouter API Key.
2. Ensure Ollama is running and pull the standard local models.
3. Automatically inject Model Context Protocol (MCP) servers into your IDE!

---

## 💻 Usage & Commands

You can run your team entirely from your terminal!

### Start a New Project (GitHub Setup)
Inject standard team `.github` templates, `CODEOWNERS`, and Branching Strategies into any new repository:
```bash
turma setup-github
```

### Build a Feature
Plan, architect, implement, QA, and commit a new feature:
```bash
turma feature "build a fullstack authentication system with JWT"
```
*(Need it to be 100% free and offline? Just add `--local`!)*
```bash
turma feature --local "build a fullstack authentication system with JWT"
```

### Clean Your Workspace
Ensure your project adheres to standards and clean out bloatware:
```bash
turma cleanup "remove unused boilerplate and ensure docker is setup"
```

### Refactor Code
Clean up messy logic without breaking behavior:
```bash
turma refactor "apply the repository pattern" src/controllers/
```

---

## 🤝 Contributing
Read the [Contributing Guidelines](docs/CONTRIBUTING.md) for details on our branching strategy and PR workflows.

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.