import os
import sys
from dotenv import load_dotenv

load_dotenv()

if not os.getenv("OPENROUTER_API_KEY"):
    print("Missing OPENROUTER_API_KEY. Copy .env.example to .env and add your key.")
    sys.exit(1)

os.makedirs("output", exist_ok=True)

from src.crew import build_crew  # noqa: E402  (import after env is loaded)


def main():
    if len(sys.argv) < 2:
        print('Usage: python main.py "your project idea here"')
        sys.exit(1)

    project_idea = " ".join(sys.argv[1:])
    print(f"\nRunning AI dev team on: {project_idea}\n")

    crew = build_crew(project_idea)
    result = crew.kickoff()

    print("\n--- Done. Outputs written to ./output/ ---\n")
    print(result)


if __name__ == "__main__":
    main()
