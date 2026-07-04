# My Vision for Turma

I don’t want another simple AI coding wrapper. I want to build a real, high-functioning software engineering department that lives on my machine.

Based on my research, software development is a socio-technical system—it fails when individual developers work in isolation, and it succeeds when there is a tight "coordination fit" between roles, responsibilities, and communication. I want to apply these exact organizational principles to AI agents.

This is what I am building and why:

### 1. I am the CEO, not the developer.
I want to sit at the top of the hierarchy. I shouldn't be writing markdown specifications, translating API contracts, or trying to debug minor errors manually. I want to:

* Pass my raw ideas to an AI Manager who understands my intent.
* Let that Manager orchestrate, delegate, and review the work of specialized agents (Researchers, Architects, Developers, SDETs) below it.
* Have the Manager present me with a single, high-level, completed build report.
* Review it, type in my feedback, and have the team iterate automatically until I approve.

### 2. I want specialized roles with strict boundaries.
A single LLM fails when it is asked to do everything at once. I want a team of specialists that coordinate:

* The Researcher to check the web and fact-check APIs first.
* The Architect to design the blueprint and define strict contracts.
* The Developers to write backend and frontend code to match those contracts exactly.
* The SDET to write tests to deliberately try to break the code.
* The Refactoring Specialist to keep it clean.

### 3. Automating My Web-Research-to-IDE Workflow
Normally, my coding workflow starts in a browser. I use ChatGPT, Gemini, and Claude AI chat on the web to research libraries, compare architectures, and brainstorm ideas. Once I have the answer, I copy-paste those findings to prompt my IDE (Cursor/Antigravity).

`Turma` is built to automate and enhance this exact workflow:

* **Automated Research**: Instead of me manually opening multiple browser tabs, my local Researcher Agent uses the web search tools to gather documentation, compare APIs, and find GitHub examples.
* **A Solid Starting Spec**: The Researcher feeds this straight to the Architect, who documents it in `docs/architecture.md`.
* **IDE Context**: When I use my premium IDE models (like Claude 3.5 Sonnet or Gemini Pro in Antigravity), they don't have to guess or wait for me to paste web research. They read the generated `docs/architecture.md` and `docs/scope.md` immediately, executing my features perfectly on the first try.

### 4. The Reality: Free Credit Management & Local Fallbacks
My daily workflow relies heavily on premium IDE models. However, I frequently run out of free credits, forcing me to rotate accounts or find alternative ways to keep coding without paying out-of-pocket.

Because of this, I need a flexible hybrid engine:

* **When I have IDE Credits**: I use my AI team strictly as the Architect & Researcher (using the `plan_feature` tool). They do the heavy planning and research, and then I let my premium IDE models (like Gemini Pro or Claude Sonnet) write the actual code based on those blueprints. This gets me top-tier code quality.
* **When I Run Out of Credits**: I need a 100% free fallback. I will switch to `run_full_pipeline` and let my local Ollama instance (`qwen2.5-coder:7b`) running on my RTX 4050 GPU write the actual code and backend files. It costs me absolutely nothing, has no rate limits, and keeps my momentum going even when my cloud accounts are locked out.

### 5. I want it integrated where I actually work.
I don't want to switch to a separate browser tab or CLI window to build software.

* I want my team to plug directly into my IDE (Cursor, VS Code, Antigravity) via the Model Context Protocol (MCP).
* The IDE is my control room. I can choose to invoke the local team or the cloud team dynamically based on my current credit situation.

### 6. I want a "Grandma Simple" setup that is publishable.
If I share or publish this tool, I don't want people struggling with `.env` files, cloning repositories, or manually installing dependencies. I want a clean, global Python package. A user should only have to type `turma init` in their terminal to have their keys saved, local models pulled, and their IDE auto-configured.
