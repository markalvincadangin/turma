import json
from crewai.tools import tool

@tool("Web Search")
def web_search_tool(query: str) -> str:
    """Searches the web for the given query and returns top results. Useful for researching newest tech or documentation."""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=5)]
            return json.dumps(results, indent=2)
    except Exception as e:
        return f"Error performing web search: {str(e)}"

@tool("Read File")
def file_read_tool(file_path: str) -> str:
    """Reads the contents of a file from the local filesystem."""
    try:
        from pathlib import Path
        path = Path(file_path)
        if not path.exists():
            return f"Error: File {file_path} does not exist."
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"

@tool("Write File")
def file_write_tool(file_path: str, content: str) -> str:
    """Writes the given content to a file on the local filesystem, creating directories if needed. Overwrites if exists."""
    try:
        from pathlib import Path
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"Successfully wrote to {file_path}"
    except Exception as e:
        return f"Error writing file: {str(e)}"

@tool("Git Command")
def git_tool(command: str) -> str:
    """Executes a basic Git command. Pass only the arguments after 'git', e.g., 'status', 'checkout -b feature/xyz', 'add .', or 'commit -m \"msg\"'."""
    try:
        import subprocess
        import shlex
        from pathlib import Path
        
        cwd = Path.cwd()
        # Automatically initialize git repo if it doesn't exist
        if not (cwd / ".git").exists():
            subprocess.run(['git', 'init'], cwd=cwd, capture_output=True)
            
        parsed_args = shlex.split(command)
        result = subprocess.run(
            ['git'] + parsed_args,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False
        )
        if result.returncode != 0:
            return f"Git error: {result.stderr}"
        return result.stdout if result.stdout else f"Git {command} executed successfully."
    except Exception as e:
        return f"Error executing git command: {str(e)}"

@tool("List Directory")
def directory_list_tool(directory_path: str) -> str:
    """Lists the contents of a directory. Useful for inspecting the project structure to find bloated files."""
    try:
        import os
        from pathlib import Path
        path = Path(directory_path)
        if not path.exists() or not path.is_dir():
            return f"Error: Directory {directory_path} does not exist."
        contents = []
        for root, dirs, files in os.walk(path):
            if '.git' in dirs:
                dirs.remove('.git')  # ignore .git folder
            if 'venv' in dirs:
                dirs.remove('venv') # ignore venv
            if '__pycache__' in dirs:
                dirs.remove('__pycache__')
            level = root.replace(str(path), '').count(os.sep)
            indent = ' ' * 4 * (level)
            contents.append(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 4 * (level + 1)
            for f in files:
                contents.append(f"{subindent}{f}")
        return "\n".join(contents)
    except Exception as e:
        return f"Error listing directory: {str(e)}"

@tool("Delete File")
def file_delete_tool(file_path: str) -> str:
    """Deletes a file from the filesystem. MUST ONLY BE USED on scratch files, temp files, or unused boilerplate."""
    try:
        from pathlib import Path
        path = Path(file_path)
        if not path.exists():
            return f"Error: File {file_path} does not exist."
        path.unlink()
        return f"Successfully deleted {file_path}"
    except Exception as e:
        return f"Error deleting file: {str(e)}"
