import argparse
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Turma CLI - Your local AI software team")
    parser.add_argument("--local", action="store_true", help="Force 100% local execution (bypasses OpenRouter for all agents)")
    subparsers = parser.add_subparsers(dest="mode", help="Mode of operation", required=True)
    
    # Init mode
    init_parser = subparsers.add_parser("init", help="Run the setup wizard")

    # Feature mode
    feature_parser = subparsers.add_parser("feature", help="Plan and implement a new feature")
    feature_parser.add_argument("idea", help="Raw idea or description of the feature")
    
    # Refactor mode
    refactor_parser = subparsers.add_parser("refactor", help="Refactor existing code")
    refactor_parser.add_argument("instruction", help="Refactoring instructions")
    refactor_parser.add_argument("files", nargs="*", help="Target files to refactor")

    # Test mode
    test_parser = subparsers.add_parser("test", help="Write unit/integration tests")
    test_parser.add_argument("instruction", help="Testing instructions")
    test_parser.add_argument("files", nargs="*", help="Target files to test")

    # Config mode
    config_parser = subparsers.add_parser("config", help="Setup DevOps/CI-CD")
    config_parser.add_argument("instruction", help="Configuration instructions")

    # Setup GitHub mode
    setup_parser = subparsers.add_parser("setup-github", help="Generate standard GitHub templates and CODEOWNERS")

    # Cleanup mode
    cleanup_parser = subparsers.add_parser("cleanup", help="Clean workspace and enforce standards")
    cleanup_parser.add_argument("instruction", help="Cleanup instructions (e.g. 'remove dummy files')")

    args = parser.parse_args()
    project_path = Path.cwd()
    
    if args.mode == "setup-github":
        github_dir = project_path / ".github"
        github_dir.mkdir(exist_ok=True)
        docs_dir = project_path / "docs"
        docs_dir.mkdir(exist_ok=True)
        
        from src.templates import PULL_REQUEST_TEMPLATE, ISSUE_TEMPLATE, CODEOWNERS_TEMPLATE, CONTRIBUTING_TEMPLATE
        
        (github_dir / "PULL_REQUEST_TEMPLATE.md").write_text(PULL_REQUEST_TEMPLATE)
        (github_dir / "ISSUE_TEMPLATE.md").write_text(ISSUE_TEMPLATE)
        (github_dir / "CODEOWNERS").write_text(CODEOWNERS_TEMPLATE)
        (docs_dir / "CONTRIBUTING.md").write_text(CONTRIBUTING_TEMPLATE)
        
        print(f"✅ Generated GitHub templates in {github_dir}")
        print(f"✅ Generated Contributing guidelines in {docs_dir}")
        return

    if args.mode == "init":
        from src.init_wizard import run_init
        run_init()
        return

    idea = getattr(args, 'idea', getattr(args, 'instruction', ''))
    target_files = getattr(args, "files", None)

    print(f"Starting Turma in {args.mode.upper()} mode...")
    print(f"Target path: {project_path}")
    
    try:
        from src.crew import build_crew
        crew = build_crew(project_idea=idea, project_path=project_path, mode=args.mode, target_files=target_files, local_only=args.local)
        # Note: CrewAI kickoff is synchronous.
        while True:
            result = crew.kickoff()
            print("\n========================================")
            print("MANAGER REPORT")
            print("========================================")
            print(result)
            print("\n")
            
            feedback = input("CEO (You): Please review the build. Enter feedback to iterate, or type 'approve' to finish: ").strip()
            if feedback.lower() in ['approve', 'a', 'yes', 'y']:
                print("\n--- Execution Complete ---")
                break
            
            # Append feedback as a new task to force the Manager to iterate
            from crewai import Task
            feedback_task = Task(
                description=f"The CEO rejected the build with this feedback: '{feedback}'. Please update the codebase to fix this.",
                expected_output="A successful update incorporating the CEO's feedback."
            )
            crew.tasks.append(feedback_task)
            
            # CrewAI state mutation workaround: clear manager tools before second kickoff
            if hasattr(crew, 'manager') and crew.manager:
                crew.manager.tools = []
            if hasattr(crew, '_manager') and getattr(crew, '_manager'):
                crew._manager.tools = []
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
