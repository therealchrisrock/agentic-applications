#!/usr/bin/env python3
"""
Update script to modify the existing claude_agent.py for uv environment compatibility.
Run this from the backend/scripts directory.
"""

import shutil
from pathlib import Path

def update_claude_agent():
    """Update the existing claude_agent.py with uv compatibility"""
    
    script_dir = Path(__file__).parent
    agent_file = script_dir / "claude_agent.py"
    backup_file = script_dir / "claude_agent.py.backup"
    
    # Create backup
    if agent_file.exists():
        shutil.copy2(agent_file, backup_file)
        print(f"✅ Backup created: {backup_file}")
    
    # Read the current file
    with open(agent_file, 'r') as f:
        content = f.read()
    
    # Apply key modifications for uv compatibility
    modifications = [
        # Update __init__ method to detect backend/scripts location
        (
            'def __init__(self, project_root: str = "."):',
            '''def __init__(self, project_root: str = None):
        # If no project_root specified and we're in backend/scripts, go up to monorepo root
        if project_root is None:
            current_dir = Path.cwd()
            if current_dir.name == "scripts" and current_dir.parent.name == "backend":
                # We're in backend/scripts, go up two levels to project root
                project_root = current_dir.parent.parent
                print(f"🔍 Detected backend/scripts location, using project root: {project_root}")
            else:
                project_root = "."
        
        self.script_dir = Path.cwd()  # Where the agent is running from'''
        ),
        
        # Add uv commands to config
        (
            '"build_command": "pnpm build",',
            '''"build_command": "pnpm build",
            "backend_test_command": "uv run pytest",  # Use uv for Python tests
            "backend_install_command": "uv sync",     # Use uv for dependencies'''
        ),
        
        # Add python_env to config
        (
            '"max_execution_time": 14400',
            '''"max_execution_time": 14400,       # 4 hours max execution time (safety limit)
            "python_env": "uv"                 # Use uv for Python environment management'''
        )
    ]
    
    # Apply modifications
    for old, new in modifications:
        if old in content:
            content = content.replace(old, new)
            print(f"✅ Applied modification: {old[:50]}...")
        else:
            print(f"⚠️  Could not find: {old[:50]}...")
    
    # Write updated content
    with open(agent_file, 'w') as f:
        f.write(content)
    
    print(f"✅ Updated {agent_file}")
    print(f"🔧 Agent now configured for uv environment")
    print(f"📁 Will auto-detect project root when run from backend/scripts")

if __name__ == "__main__":
    update_claude_agent()
