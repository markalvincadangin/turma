"""
MCP server wrapping the Turma CrewAI pipeline.

This is what lets Cursor, VS Code, or Antigravity call your crew directly from chat,
grounded dynamically in the open codebase folder.

Exposed tools:
  - plan_feature        : PO + Architect only. recommended default.
  - run_full_pipeline    : PO -> Architect -> Devs -> QA -> DevOps.
  - refactor_code       : Architect + Backend Dev + QA to optimize existing files.
  - write_tests         : QA Tester to write unit/integration tests.
  - setup_deployment    : DevOps to configure Docker and CI/CD pipelines.
  - read_project_docs    : Reads local docs/scope.md, architecture.md, decisions.md.
"""

import sys
import os
import asyncio
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")
sys.path.insert(0, str(PROJECT_ROOT))

from mcp.server.fastmcp import FastMCP  # noqa: E402
from crewai import Crew, Process  # noqa: E402
from src.agents import product_owner, architect  # noqa: E402
from src.tasks import build_tasks  # noqa: E402
from src.crew import build_crew  # noqa: E402

mcp = FastMCP("turma")

# --- Dynamic Target Directory Resolution ---
# When spawned by the IDE, the process Current Working Directory (CWD) matches
# the root of the active workspace folder (e.g., /home/markc/projects/web-dev/havenstay).
# If CWD is the tool's own folder, we write locally. Otherwise, we write directly
# to the active workspace project.
CWD = Path.cwd()
if (CWD / "mcp_server").exists() or CWD.name in ["ai-dev-team", "turma"]:
    TARGET_DIR = PROJECT_ROOT
else:
    TARGET_DIR = CWD

DOCS_DIR = TARGET_DIR / "docs"
OUTPUT_DIR = TARGET_DIR / "output"


def _append_doc(filename: str, heading: str, content: str) -> None:
    """Append a timestamped entry to a shared doc, never overwrite history."""
    DOCS_DIR.mkdir(exist_ok=True, parents=True)
    path = DOCS_DIR / filename
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = f"\n## {heading} — {timestamp}\n\n{content}\n"
    with open(path, "a", encoding="utf-8") as f:
        f.write(entry)


def _resolve_paths(target_files: list[str]) -> list[str]:
    """Resolve file paths relative to the active target workspace directory."""
    if not target_files:
        return []
    resolved = []
    for f in target_files:
        path = Path(f)
        if not path.is_absolute():
            path = TARGET_DIR / path
        resolved.append(str(path))
    return resolved


@mcp.tool()
async def plan_feature(idea: str) -> str:
    """
    Run the Product Owner and Architect agents on a project idea.
    Produces a scope + architecture plan, no code. This is the recommended
    default: let CrewAI plan, then implement the result yourself with your
    IDE's own coding agent, grounded in read_project_docs().
    Appends results to docs/scope.md and docs/architecture.md inside the active project.
    """
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    tasks = build_tasks(idea, project_path=TARGET_DIR, mode="feature")
    planning_tasks = tasks[:2]  # scope_task, architecture_task only

    crew = Crew(
        agents=[product_owner, architect],
        tasks=planning_tasks,
        process=Process.sequential,
        verbose=False,
    )
    import io
    from contextlib import redirect_stdout, redirect_stderr
    def run_silently():
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return crew.kickoff()
            
    await asyncio.to_thread(run_silently)

    scope_text = (OUTPUT_DIR / "01_scope.md").read_text(encoding="utf-8")
    architecture_text = (OUTPUT_DIR / "02_architecture.md").read_text(encoding="utf-8")

    _append_doc("scope.md", idea, scope_text)
    _append_doc("architecture.md", idea, architecture_text)

    return (
        f"Planned: {idea}\n\n"
        f"Target directory: {TARGET_DIR}\n\n"
        f"--- SCOPE ---\n{scope_text}\n\n"
        f"--- ARCHITECTURE ---\n{architecture_text}\n\n"
        f"Appended to docs/scope.md and docs/architecture.md inside {TARGET_DIR}. "
        f"Implement against this plan - nothing outside it."
    )


@mcp.tool()
async def run_full_pipeline(idea: str) -> str:
    """
    Run the complete 6-role crew (PO, Architect, Backend, Frontend, QA, DevOps).
    Slower and uses more tokens than plan_feature, and code quality depends
    on whichever models are currently assigned in src/agents.py.
    Use when you want a first-pass draft implementation, not just a plan.
    """
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    # Temporarily change directory to target dir during execution so CrewAI output_files
    # get written directly to the target project folder instead of the tool root.
    old_cwd = os.getcwd()
    try:
        os.chdir(str(TARGET_DIR))
        # Ensure target output directory exists locally
        (TARGET_DIR / "output").mkdir(exist_ok=True)
        
        crew = build_crew(idea, project_path=TARGET_DIR, mode="feature")
        import io
        from contextlib import redirect_stdout, redirect_stderr
        def run_silently():
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                return crew.kickoff()
                
        await asyncio.to_thread(run_silently)
    finally:
        os.chdir(old_cwd)

    qa_path = OUTPUT_DIR / "05_qa_report.md"
    qa_text = qa_path.read_text(encoding="utf-8") if qa_path.exists() else "(no QA report found)"

    return (
        f"Full pipeline finished for: {idea}\n\n"
        f"Target directory: {TARGET_DIR}\n"
        f"Check output/01_scope.md through output/06_deploy.md for full detail.\n\n"
        f"--- QA VERDICT ---\n{qa_text}"
    )


@mcp.tool()
async def run_full_pipeline_local(idea: str) -> str:
    """
    Run the complete 6-role crew ENTIRELY OFFLINE using the local Ollama GPU model.
    Bypasses OpenRouter completely. Use this as your 100% free fallback.
    """
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    
    old_cwd = os.getcwd()
    try:
        os.chdir(str(TARGET_DIR))
        (TARGET_DIR / "output").mkdir(exist_ok=True)
        
        crew = build_crew(idea, project_path=TARGET_DIR, mode="feature", local_only=True)
        import io
        from contextlib import redirect_stdout, redirect_stderr
        def run_silently():
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                return crew.kickoff()
                
        await asyncio.to_thread(run_silently)
    finally:
        os.chdir(old_cwd)

    qa_path = OUTPUT_DIR / "05_qa_report.md"
    qa_text = qa_path.read_text(encoding="utf-8") if qa_path.exists() else "(no QA report found)"

    return (
        f"Full offline pipeline finished for: {idea}\n\n"
        f"Target directory: {TARGET_DIR}\n"
        f"Check output/01_scope.md through output/06_deploy.md for full detail.\n\n"
        f"--- QA VERDICT ---\n{qa_text}"
    )


@mcp.tool()
async def refactor_code(instruction: str, target_files: list[str] = None) -> str:
    """
    Refactor targeted source code files using the Architect, Developer, and QA agents.
    Does not introduce new features; focuses on design patterns, logic splits, or performance.
    """
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    resolved_files = _resolve_paths(target_files)
    
    old_cwd = os.getcwd()
    try:
        os.chdir(str(TARGET_DIR))
        (TARGET_DIR / "output").mkdir(exist_ok=True)
        
        crew = build_crew(
            project_idea=instruction,
            project_path=TARGET_DIR,
            mode="refactor",
            target_files=resolved_files
        )
        import io
        from contextlib import redirect_stdout, redirect_stderr
        def run_silently():
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                return crew.kickoff()
                
        await asyncio.to_thread(run_silently)
    finally:
        os.chdir(old_cwd)

    refactor_plan = (OUTPUT_DIR / "01_refactor_plan.md").read_text(encoding="utf-8")
    refactor_qa = (OUTPUT_DIR / "03_refactor_qa.md").read_text(encoding="utf-8")

    return (
        f"Refactor pipeline completed.\n"
        f"Target directory: {TARGET_DIR}\n\n"
        f"--- REFACTOR PLAN ---\n{refactor_plan}\n\n"
        f"--- QA VERDICT ---\n{refactor_qa}\n\n"
        f"Refactored code saved in target project output/02_refactored_code.md"
    )


@mcp.tool()
async def write_tests(instruction: str, target_files: list[str] = None) -> str:
    """
    Write unit/integration tests for targeted source files using the QA Tester agent.
    Tailors output to your tech stack.
    """
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    resolved_files = _resolve_paths(target_files)

    old_cwd = os.getcwd()
    try:
        os.chdir(str(TARGET_DIR))
        (TARGET_DIR / "output").mkdir(exist_ok=True)
        
        crew = build_crew(
            project_idea=instruction,
            project_path=TARGET_DIR,
            mode="test",
            target_files=resolved_files
        )
        import io
        from contextlib import redirect_stdout, redirect_stderr
        def run_silently():
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                return crew.kickoff()
                
        await asyncio.to_thread(run_silently)
    finally:
        os.chdir(old_cwd)

    test_code = (OUTPUT_DIR / "01_tests.md").read_text(encoding="utf-8")

    return (
        f"Testing pipeline completed.\n"
        f"Target directory: {TARGET_DIR}\n\n"
        f"--- GENERATED TESTS ---\n{test_code}\n\n"
        f"Test files saved in target project output/01_tests.md"
    )


@mcp.tool()
async def setup_deployment(instruction: str) -> str:
    """
    Configure Docker containers and CI/CD pipelines (GitHub Actions) for the project stack.
    """
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)

    old_cwd = os.getcwd()
    try:
        os.chdir(str(TARGET_DIR))
        (TARGET_DIR / "output").mkdir(exist_ok=True)
        
        crew = build_crew(
            project_idea=instruction,
            project_path=TARGET_DIR,
            mode="config"
        )
        import io
        from contextlib import redirect_stdout, redirect_stderr
        def run_silently():
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                return crew.kickoff()
                
        await asyncio.to_thread(run_silently)
    finally:
        os.chdir(old_cwd)

    config_output = (OUTPUT_DIR / "01_deployment_config.md").read_text(encoding="utf-8")

    return (
        f"DevOps configuration pipeline completed.\n"
        f"Target directory: {TARGET_DIR}\n\n"
        f"--- DEPLOY CONFIG ---\n{config_output}\n\n"
        f"Deploy configs saved in target project output/01_deployment_config.md"
    )


@mcp.tool()
def read_project_docs() -> str:
    """
    Read the current shared project docs: scope, architecture, decisions from the active workspace.
    Call this before implementing anything, so you're grounded in what's
    already been decided instead of guessing or contradicting earlier choices.
    """
    parts = []
    for name in ("scope.md", "architecture.md", "decisions.md"):
        path = DOCS_DIR / name
        if path.exists():
            parts.append(f"=== {name} ===\n{path.read_text(encoding='utf-8')}")
    return "\n\n".join(parts) if parts else "No docs found yet - run plan_feature first."


if __name__ == "__main__":
    mcp.run(transport="stdio")