# Turma — Specification & Roadmap

`Turma` is a role-based multi-agent development framework built to reflect the reality that software development is a **socio-technical system**. It fails when developers work in isolation, and succeeds when there is a tight "coordination fit" between roles.

---

## 1. Core Philosophy (The Vision)

### The "CEO -> Manager" Principle
We solve the failures of single-LLM coding by putting you at the top of a structured hierarchy. You don't write specifications; you act as the CEO.

```mermaid
graph TD
    User[👤 You / CEO] -->|Requests Feature| IDE[🤖 IDE AI / CLI]
    IDE -->|Invokes MCP| Manager[👑 Manager Agent]
    
    Manager -- Delegates --> Research[🔍 Researcher]
    Manager -- Delegates --> Arch[🏗️ Architect]
    Manager -- Delegates --> Devs[💻 Backend/Frontend]
    Manager -- Delegates --> SDET[🧪 Test Engineer]
    
    Research -. Returns findings .-> Manager
    Arch -. Returns blueprints .-> Manager
    Devs -. Returns code .-> Manager
    
    Manager -->|Summarizes & Iterates| IDE
    IDE -->|Asks for feedback| User
```

### The Hybrid Model Strategy (Local + Cloud)
Built around the reality of IDE credit limits and the need for free local fallbacks:
*   **Local (Ollama)**: Runs the heavy lifting (Execution Team: Researcher, Architect, Developers, SDET, DevOps) for free on local hardware (e.g., RTX 4050 6GB VRAM) using the **Qwen 2.5 Coder 7B** model.
*   **Cloud (OpenRouter)**: Kept strictly for the **Manager** and **QA Analyst** (`deepseek-chat`). Managing a team and reviewing entire codebases requires a massive context window and complex reasoning that exceeds 7B local models.

---

## 2. System Architecture & Context Flow

The Manager dynamically assigns tasks based on the project phase, utilizing short-term and entity memory to recall decisions across iterations.

| Role | Purpose | Required Model |
| :--- | :--- | :--- |
| **👑 Manager** | Understands CEO prompt, delegates tasks, evaluates results, handles iterative feedback. | `OpenRouter` |
| **🔍 Researcher** | Browses the live internet (DuckDuckGo) for GitHub docs, latest frameworks, and APIs. | `Local Ollama` |
| **🏗️ Architect** | Designs data models, API contracts, and folder structures. | `Local Ollama` |
| **💻 Developers** | Implements the codebase exactly to the architect's spec (Backend & Frontend). | `Local Ollama` |
| **🧪 SDET** | Writes robust unit and integration tests to break the code systematically. | `Local Ollama` |
| **🧹 Refactorer** | Cleans code smells and extracts patterns without altering business logic. | `Local Ollama` |

---

## 3. Automating the Web-Research-to-IDE Workflow (MCP)

`Turma` runs as an MCP (Model Context Protocol) server. Instead of manually Googling libraries and pasting context into your IDE, the server automates it:

*   **`plan_feature(idea)`**: The Researcher Agent searches the web, the Architect writes the blueprints, and your premium IDE AI (Claude Sonnet / Gemini Pro) can then read those blueprints to write the code.
*   **`run_full_pipeline(idea)`**: Runs all 6 roles to generate starter code locally for free (the ultimate credit fallback).
*   **`refactor_code(instruction, target_files)`**: runs Architect + Refactorer + QA.
*   **`write_tests(instruction, target_files)`**: runs the SDET agent to write tests.

---

## 4. Feature Roadmap

### Phase 1: Robustness & Reliability (Completed ✅)
*   **[x] Sync/Async Event Loop Fix**: Wrapped CrewAI's blocking `kickoff()` in `asyncio.to_thread`.
*   **[x] Codebase Grounding (Analyzer)**: Dynamic scanner (`src/project_analyzer.py`) that feeds workspace context to agents.
*   **[x] Specialized Task Routing**: Added `refactor`, `test`, and `config` pipelines with agent filtering.

### Phase 2: Autonomous Quality Loop (Completed ✅)
*   **[x] Hierarchical Management**: Switched from Sequential to Hierarchical processing.
*   **[x] Interactive CEO Review Loop**: The CLI pauses after execution to ask the human for feedback, triggering a new iteration if the build is rejected.
*   **[x] Socio-Technical Role Split**: Added specialized `sdet`, `researcher`, and `refactoring_specialist` agents.

### Phase 3: Project Memory (Next Up)
*   **[ ] Automatic Decisions Ledger**: A summarizer agent that runs at the end of each generation, extracts structural choices (e.g., using `Zustand` over `Redux`), and appends them to `docs/decisions.md`.
*   **[ ] Resume/Checkpoint `--resume`**: Track completed tasks in a `.crew_state` file. If a run crashes, resume from the last successful step instead of starting over.

---

## 5. Compatibility & Setup Guide

We have introduced a "Grandma Simple" CLI wizard to handle configuration securely. A user should only have to type `turma init` in their terminal to have their keys saved, local models pulled, and their IDE auto-configured.
