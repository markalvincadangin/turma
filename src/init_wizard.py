import os
import sys
import subprocess
from pathlib import Path
from src.config import save_config, get_config

def setup_ide():
    print("\n[3] IDE MCP Server Configuration")
    print("We can automatically configure your IDE to use the turma MCP server.")
    ide = input("Which IDE do you want to configure? (cursor/vscode/antigravity/none) [none]: ").strip().lower()
    
    if ide not in ['cursor', 'vscode', 'antigravity']:
        print("Skipping IDE configuration.")
        return

    import src
    package_dir = Path(src.__file__).parent.parent
    server_py = package_dir / "mcp_server" / "server.py"
    python_exe = sys.executable

    mcp_config = {
        "mcpServers": {
            "turma": {
                "command": python_exe,
                "args": [str(server_py)]
            }
        }
    }
    
    target_file = None
    if ide == 'antigravity':
        target_file = Path.home() / ".gemini" / "config" / "mcp_config.json"
    elif ide == 'cursor':
        target_file = Path.cwd() / ".cursor" / "mcp.json"
    elif ide == 'vscode':
        target_file = Path.cwd() / ".vscode" / "mcp.json"
        
    import json
    if target_file:
        target_file.parent.mkdir(parents=True, exist_ok=True)
        existing = {}
        if target_file.exists():
            try:
                with open(target_file, "r") as f:
                    existing = json.load(f)
            except Exception:
                pass
        
        if "mcpServers" not in existing:
            existing["mcpServers"] = {}
            
        existing["mcpServers"]["turma"] = mcp_config["mcpServers"]["turma"]
        
        with open(target_file, "w") as f:
            json.dump(existing, f, indent=2)
        print(f"✅ Successfully configured {ide} at {target_file}")


def run_init():
    print("========================================")
    print("Welcome to Turma Setup Wizard!")
    print("========================================")
    
    config = get_config()

    # 1. API Key
    print("\n[1] OpenRouter API Key Setup")
    print("We use OpenRouter (specifically deepseek-chat) for QA testing because it requires large context windows.")
    current_key = config.get("OPENROUTER_API_KEY", "")
    if current_key:
        print(f"Current key starts with: {current_key[:8]}...")
    
    key = input("Enter your OpenRouter API Key (leave blank to keep current): ").strip()
    if key:
        config["OPENROUTER_API_KEY"] = key
        save_config(config)
        print("✅ API Key saved securely.")
    elif current_key:
        print("Keeping existing API Key.")
    else:
        print("No key provided. (You can still run tests by setting the OPENROUTER_API_KEY env var).")

    # 2. Ollama Pull
    print("\n[2] Local Model Setup")
    print("We use Ollama with 'qwen2.5-coder:7b' for local agents.")
    pull = input("Do you want to pull/update the model now? (y/n) [y]: ").strip().lower()
    if pull in ('y', '', 'yes'):
        try:
            print("Running 'ollama pull qwen2.5-coder:7b'...")
            subprocess.run(["ollama", "pull", "qwen2.5-coder:7b"], check=True)
            print("✅ Model pulled successfully!")
        except Exception as e:
            print(f"❌ Error pulling model. Make sure Ollama is installed and running. Error: {e}")
    else:
        print("Skipping model pull.")

    # 3. IDE Config
    setup_ide()

    print("\n========================================")
    print("Setup complete! You can now run your team:")
    print("  turma feature \"make a simple node.js server\"")
    print("========================================")
