"""
Task chain supporting dynamic modes (feature planning, codebase refactoring,
unit/integration testing, and deployment setup) grounded in active codebase summaries.
"""

from pathlib import Path
from crewai import Task
from src.agents import product_owner, architect, backend_dev, frontend_dev, qa_tester, devops, context_manager, workspace_manager, release_manager
from src.project_analyzer import analyze_project


def build_tasks(
    project_idea: str,
    project_path: Path = None,
    mode: str = "feature",
    target_files: list[str] = None
) -> list[Task]:
    """
    Build a list of tasks tailored to the operation mode (feature, refactor, test, config)
    and grounded in the target project structure.
    """
    project_path = project_path or Path.cwd()
    project_context = analyze_project(project_path)
    
    target_files_str = f"Target files: {', '.join(target_files)}" if target_files else "No specific files targeted."

    # --- Mode 1: Feature Planning Pipeline ---
    if mode == "feature":
        scope_task = Task(
            description=(
                f"Project idea: '{project_idea}'.\n\n"
                f"Ground yourself in the existing project layout if applicable:\n{project_context}\n\n"
                "Write a prioritized feature list for a first working version (MVP). "
                "Separate 'must have' from 'nice to have, later'. Be specific and concrete — "
                "no vague statements like 'good UX'."
            ),
            expected_output="A markdown feature scope document with Must-Have and Later sections.",
            agent=product_owner,
            output_file="output/01_scope.md",
        )

        architecture_task = Task(
            description=(
                "Based on the feature scope and existing codebase layout, design the technical blueprint. "
                "Specify data model updates, API contracts, suggested stack changes, and folder changes. "
                "Ensure your folder structure matches the existing folder conventions. Use the Write File tool to write your actual architecture document to docs/architecture.md, DO NOT just output it in your final answer."
            ),
            expected_output="A markdown architecture document covering data model, API contract, "
                             "stack choice, and folder structure.",
            agent=architect,
            output_file="output/02_architecture.md",
        )

        backend_task = Task(
            description=(
                "Use the Read File tool to read output/02_architecture.md. Implement the backend per the architecture doc: data models and the API "
                "endpoints listed. Output real code, not pseudocode. Align it with the existing codebase structure. "
                "If anything in the architecture is ambiguous, state your assumption explicitly at the top. CRITICAL: You MUST use the Write File tool to write your code to the actual project files on disk (e.g., src/main.py or backend/api.js). DO NOT output raw code blocks in your final answer. Your final answer should just be a summary of the files you wrote."
            ),
            expected_output="Backend source code (data models + API routes) as code blocks, "
                             "with file paths indicated.",
            agent=backend_dev,
            output_file="output/03_backend.md",
        )

        frontend_task = Task(
            description=(
                "Use the Read File tool to read output/02_architecture.md. Implement the frontend UI against the architecture's API contract and the "
                "feature scope. Output real code, not pseudocode. Align it with existing conventions. CRITICAL: You MUST use the Write File tool to write your code to the actual project files on disk (e.g., frontend/src/App.js). DO NOT output raw code blocks in your final answer. Your final answer should just be a summary of the files you wrote."
            ),
            expected_output="Frontend source code as code blocks, with file paths indicated.",
            agent=frontend_dev,
            output_file="output/04_frontend.md",
        )

        qa_task = Task(
            description=(
                "Use the Read File tool to read output/02_architecture.md, output/03_backend.md, and output/04_frontend.md. Review the backend and frontend code against the scope and architecture. "
                "List every bug, missing error case, and scope gap you find. End with a clear "
                "verdict: PASS or FAIL. If FAIL, list the specific fixes required before this "
                "can move to deployment."
            ),
            expected_output="A markdown QA report with findings and a PASS/FAIL verdict.",
            agent=qa_tester,
            output_file="output/05_qa_report.md",
        )

        devops_task = Task(
            description=(
                "Only if the QA report verdict is PASS: produce a Dockerfile, docker-compose.yml "
                "if the stack needs multiple services, and a basic CI/CD config (GitHub Actions) "
                "that installs deps, runs tests, and builds the container. If QA verdict is FAIL, "
                "output only: 'BLOCKED: QA did not pass. Fix the issues in 05_qa_report.md first.'"
            ),
            expected_output="Deployment config files, or a BLOCKED notice.",
            agent=devops,
            output_file="output/06_deploy.md",
        )

        
        context_task = Task(
            description=(
                "Read the final QA report and Architecture documents using the Read File tool. "
                "Extract the permanent design and architecture choices and append them to docs/decisions.md "
                "using the Write File tool."
            ),
            expected_output="Updated docs/decisions.md file with new decisions.",
            agent=context_manager,
        )

        
        release_task = Task(
            description=(
                "The code is written and tested. Use the Git Command tool to: "
                "1. Create a new branch (e.g., 'feature/xyz' or 'refactor/xyz'). "
                "2. Add the modified files. "
                "3. Commit them using Conventional Commits. "
                "Finally, output instructions for the human CEO to push and open a PR using the team's PR template."
            ),
            expected_output="Git execution log and PR instructions.",
            agent=release_manager,
            output_file="output/07_release_log.md",
        )

        return [scope_task, architecture_task, backend_task, frontend_task, qa_task, devops_task, context_task, release_task]

    # --- Mode 2: Refactoring Pipeline ---
    elif mode == "refactor":
        refactor_plan_task = Task(
            description=(
                f"Instruction: '{project_idea}'.\n"
                f"{target_files_str}\n\n"
                f"Analyze the existing codebase layout:\n{project_context}\n\n"
                "Create a technical plan to refactor the targeted files. Identify design patterns, "
                "redundancy cleanups, logic splits, or performance optimizations to make. "
                "Keep existing functionality intact."
            ),
            expected_output="A markdown refactoring plan detailing targeted files, goals, and changes.",
            agent=architect,
            output_file="output/01_refactor_plan.md",
        )

        refactor_exec_task = Task(
            description=(
                "Implement the code refactoring based on the refactoring plan. "
                "Write clean, optimized code blocks replacing the old logic. CRITICAL: You MUST use the Write File tool to write your refactored code to the actual project files on disk, overwriting the old ones. DO NOT output raw code blocks in your final answer. Your final answer should just be a summary of the files you modified."
            ),
            expected_output="Refactored source code as complete code blocks with file paths.",
            agent=backend_dev,
            output_file="output/02_refactored_code.md",
        )

        refactor_qa_task = Task(
            description=(
                "Verify the refactored code blocks against the original refactoring plan. "
                "Verify that no functional business logic has been broken. Return a PASS/FAIL verdict."
            ),
            expected_output="QA verification report with PASS/FAIL verdict.",
            agent=qa_tester,
            output_file="output/03_refactor_qa.md",
        )

        
        release_task = Task(
            description=(
                "The code is written and tested. Use the Git Command tool to: "
                "1. Create a new branch (e.g., 'feature/xyz' or 'refactor/xyz'). "
                "2. Add the modified files. "
                "3. Commit them using Conventional Commits. "
                "Finally, output instructions for the human CEO to push and open a PR using the team's PR template."
            ),
            expected_output="Git execution log and PR instructions.",
            agent=release_manager,
            output_file="output/04_release_log.md",
        )

        return [refactor_plan_task, refactor_exec_task, refactor_qa_task, release_task]

    # --- Mode 3: Testing Pipeline ---
    elif mode == "test":
        test_write_task = Task(
            description=(
                f"Instruction: '{project_idea}'.\n"
                f"{target_files_str}\n\n"
                f"Analyze the codebase configuration:\n{project_context}\n\n"
                "Write comprehensive unit or integration tests for the targeted files. "
                "Use standard test frameworks suitable for the project stack (e.g. Jest, PyTest)."
            ),
            expected_output="Unit/Integration test code as code blocks with file paths.",
            agent=qa_tester,
            output_file="output/01_tests.md",
        )
        return [test_write_task]

    # --- Mode 4: DevOps/Deployment Pipeline ---
    elif mode == "config":
        devops_setup_task = Task(
            description=(
                f"Instruction: '{project_idea}'.\n\n"
                f"Analyze the project runtime environment and structure:\n{project_context}\n\n"
                "Generate the Dockerfile, docker-compose configuration, or CI/CD pipelines (GitHub Actions) "
                "tailored to build, test, and deploy this project stack."
            ),
            expected_output="Docker configuration files and CI/CD yaml config blocks.",
            agent=devops,
            output_file="output/01_deployment_config.md",
        )
        return [devops_setup_task]


    # --- Mode 5: Cleanup & Standards Pipeline ---
    elif mode == "cleanup":
        cleanup_task = Task(
            description=(
                f"Instruction: '{project_idea}'.\n\n"
                f"Analyze the existing codebase layout:\n{project_context}\n\n"
                "Use the List Directory tool to scan the workspace. Identify any bloated files, "
                "such as '.tmp', '.scratch', or empty boilerplate files. Use the Delete File tool "
                "to carefully remove them. NEVER delete core logic, git folders, or environments. "
                "Output a report of what was deleted and what standards were enforced."
            ),
            expected_output="A markdown cleanup report detailing what files were removed and what was checked.",
            agent=workspace_manager,
            output_file="output/01_cleanup_report.md",
        )

        devops_setup_task = Task(
            description=(
                "Review the cleaned workspace. If the project lacks a Dockerfile, docker-compose configuration, "
                "or CI/CD pipelines (GitHub Actions), generate them tailored to build, test, and deploy this project stack."
            ),
            expected_output="Docker configuration files and CI/CD yaml config blocks.",
            agent=devops,
            output_file="output/02_deployment_config.md",
        )
        return [cleanup_task, devops_setup_task]

    else:
        raise ValueError(f"Unknown operation mode: {mode}")
