from pathlib import Path
from crewai import Crew, Process
from src.agents import product_owner, architect, backend_dev, frontend_dev, qa_tester, devops, sdet, refactoring_specialist, researcher, context_manager, workspace_manager, release_manager, make_llm
from src.tasks import build_tasks


def build_crew(
    project_idea: str,
    project_path: Path = None,
    mode: str = "feature",
    target_files: list[str] = None,
    local_only: bool = False
) -> Crew:
    """
    Build a sequential Crew customized for the specified operation mode
    and containing only the agents required for that task pipeline.
    """
    project_path = project_path or Path.cwd()
    tasks = build_tasks(project_idea, project_path, mode, target_files)

    # Pick only the agents needed for the specific mode
    if mode == "feature":
        agents = [researcher, product_owner, architect, backend_dev, frontend_dev, qa_tester, devops, context_manager, release_manager]
    elif mode == "refactor":
        agents = [architect, refactoring_specialist, qa_tester, release_manager]
    elif mode == "test":
        agents = [sdet]
    elif mode == "config":
        agents = [devops]
    elif mode == "cleanup":
        agents = [workspace_manager, devops]
    else:
        raise ValueError(f"Unknown operation mode: {mode}")

    from src.agents import make_local_llm, QA_MODEL
    if local_only:
        qa_tester.llm = make_local_llm()
        manager_llm = make_local_llm()
    else:
        qa_tester.llm = make_llm(QA_MODEL)
        manager_llm = make_llm("deepseek/deepseek-chat")

    return Crew(
        agents=agents,
        tasks=tasks,
        process=Process.hierarchical,
        manager_llm=manager_llm,
        memory=not local_only,
        verbose=True,
    )
