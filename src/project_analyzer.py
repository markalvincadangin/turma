"""
Utility to scan and analyze the active project directory layout, dependencies,
and metadata. This context is injected into agent prompts to ground them in
the existing codebase.
"""

from pathlib import Path
import json

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "venv",
    ".venv",
    "__pycache__",
    "dist",
    "build",
    "out",
    ".next",
    ".nuxt",
    ".cursor",
    ".vscode",
    ".idea",
    "output",
    "docs",
}

IGNORE_FILES = {
    ".DS_Store",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    ".env",
    ".env.local",
}


def generate_tree(path: Path, prefix: str = "", depth: int = 3) -> str:
    """Generate a clean directory layout tree string up to a specified depth."""
    if depth <= 0:
        return f"{prefix}...\n"

    lines = []
    try:
        items = sorted(list(path.iterdir()), key=lambda x: (not x.is_dir(), x.name.lower()))
    except PermissionError:
        return ""

    # Filter out ignored files/directories
    filtered_items = [
        item for item in items 
        if item.name not in IGNORE_DIRS and item.name not in IGNORE_FILES and not item.name.startswith(".")
    ]

    for index, item in enumerate(filtered_items):
        is_last = index == len(filtered_items) - 1
        connector = "└── " if is_last else "├── "
        lines.append(f"{prefix}{connector}{item.name}")
        
        if item.is_dir():
            next_prefix = prefix + ("    " if is_last else "│   ")
            lines.append(generate_tree(item, next_prefix, depth - 1))

    return "".join(lines)


def get_dependencies(path: Path) -> dict:
    """Parse common package descriptors to identify dependencies and tech stack details, checking root and 1 level deep."""
    tech_stack = {
        "frameworks_detected": [],
        "framework": set(),
        "python_packages": [],
        "languages": set()
    }
    
    # Collect paths to check (root + 1 level deep dirs)
    paths_to_check = [path]
    if path.exists():
        for item in path.iterdir():
            if item.is_dir() and item.name not in IGNORE_DIRS and not item.name.startswith("."):
                paths_to_check.append(item)

    for p in paths_to_check:
        # Node.js
        pkg_json_path = p / "package.json"
        if pkg_json_path.exists():
            try:
                with open(pkg_json_path, "r", encoding="utf-8") as f:
                    import json
                    data = json.load(f)
                    tech_stack["languages"].add("JavaScript/TypeScript")
                    deps = data.get("dependencies", {})
                    tech_stack["framework"].update(deps.keys())
                    for name in ["react", "vue", "next", "express", "angular", "svelte", "nestjs"]:
                        if name in deps or any(name in dep for dep in deps):
                            if name not in tech_stack["frameworks_detected"]:
                                tech_stack["frameworks_detected"].append(name)
            except Exception:
                pass

        # Python
        req_txt_path = p / "requirements.txt"
        if req_txt_path.exists():
            try:
                with open(req_txt_path, "r", encoding="utf-8") as f:
                    lines = [line.strip().split("==")[0] for line in f if line.strip() and not line.strip().startswith("#")]
                    tech_stack["python_packages"].extend(lines)
                    tech_stack["languages"].add("Python")
                    for name in ["django", "flask", "fastapi", "crewai", "streamlit"]:
                        if any(name in line.lower() for line in lines):
                            if name not in tech_stack["frameworks_detected"]:
                                tech_stack["frameworks_detected"].append(name)
            except Exception:
                pass

        # Go
        go_mod_path = p / "go.mod"
        if go_mod_path.exists():
            tech_stack["languages"].add("Go")

        # Rust
        cargo_path = p / "Cargo.toml"
        if cargo_path.exists():
            tech_stack["languages"].add("Rust")

    # Clean up empty structures
    tech_stack["language"] = " + ".join(list(tech_stack["languages"]))
    tech_stack["framework"] = list(tech_stack["framework"])
    return {k: v for k, v in tech_stack.items() if v}


def analyze_project(path: Path) -> str:
    """Scan the workspace directory and return a structured summary of the codebase."""
    if not path.exists() or not path.is_dir():
        return "Workspace directory not found."

    tree_str = generate_tree(path)
    tech = get_dependencies(path)

    # Format output string
    lines = [
        f"Workspace Path: {path.resolve()}",
        "\n--- TECH STACK INFO ---",
    ]
    
    if "language" in tech:
        lines.append(f"Detected Language/Runtime: {tech['language']}")
    if "frameworks_detected" in tech and tech["frameworks_detected"]:
        lines.append(f"Detected Frameworks: {', '.join(tech['frameworks_detected'])}")
    if "framework" in tech and tech["framework"]:
        lines.append(f"Dependencies: {', '.join(list(tech['framework'])[:15])}...")
    if "python_packages" in tech and tech["python_packages"]:
        lines.append(f"Python Packages: {', '.join(tech['python_packages'][:15])}...")
    
    if not tech:
        lines.append("No common package files (package.json, requirements.txt) detected.")

    lines.append("\n--- DIRECTORY STRUCTURE ---")
    lines.append(tree_str if tree_str else "(empty or inaccessible)")

    return "\n".join(lines)


if __name__ == "__main__":
    # Test script directly
    test_path = Path.cwd()
    print(analyze_project(test_path))
