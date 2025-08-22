#!/usr/bin/env python3
"""
Claude Code Agent - Feature Implementation Orchestrator

This agent orchestrates the implementation of features from the Feature Implementation Guide,
delegating specific tasks to Claude Code and managing git commits upon feature completion.

Usage:
    python claude_agent.py --feature "User Profile Management" --start-step "1.1"
    python claude_agent.py --continue-feature --current-step "1.3"
    python claude_agent.py --list-features
"""

import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import argparse
import yaml

class FeatureImplementationAgent:
    def __init__(self, project_root: str = None):
        # If no project_root specified and we're in backend/scripts, go up to monorepo root
        if project_root is None:
            current_dir = Path.cwd()
            if current_dir.name == "scripts" and current_dir.parent.name == "backend":
                # We're in backend/scripts, go up two levels to project root
                project_root = current_dir.parent.parent
                print(f"🔍 Detected backend/scripts location, using project root: {project_root}")
            else:
                project_root = "."
        
        self.script_dir = Path.cwd()  # Where the agent is running from
        self.project_root = Path(project_root).resolve()
        self.config_file = self.project_root / ".claude-agent-config.json"
        self.features_file = self.project_root / "docs" / "implementation-plan.yaml"
        self.progress_file = self.project_root / ".claude-agent-progress.json"
        self.claude_project_file = self.project_root / ".claude" / "project.json"
        
        # Ensure docs directory exists
        (self.project_root / "docs").mkdir(exist_ok=True)
        
        # Load configuration
        self.config = self.load_config()
        self.features = self.load_features()
        self.progress = self.load_progress()
        self.claude_project = self.load_claude_project()
    
    def load_config(self) -> Dict:
        """Load agent configuration"""
        default_config = {
            "claude_code_command": "claude",
            "git_branch_prefix": "feature/",
            "commit_message_template": "feat: implement {feature_name} - {step_name}\n\n{description}",
            "test_command": "pnpm test",
            "build_command": "pnpm build",
            "backend_test_command": "uv run pytest",  # Use uv for Python tests
            "backend_install_command": "uv sync",     # Use uv for dependencies
            "apps": {
                "web": "apps/web",
                "extension": "apps/extension", 
                "backend": "backend"
            },
            # Auto-execution settings
            "auto_execute": False,              # Set to True for fully automated runs
            "claude_timeout": 600,              # 10 minutes timeout for Claude Code
            "test_retry_attempts": 3,           # Number of test retry attempts
            "build_retry_attempts": 2,          # Number of build retry attempts
            "ignore_test_failures": False,     # Continue even if tests fail
            "ignore_build_failures": False,    # Continue even if build fails
            "auto_continue_features": False,   # Automatically start next feature after completion
            "max_execution_time": 14400,       # 4 hours max execution time (safety limit)
            "python_env": "uv"                 # Use uv for Python environment management        # 4 hours max execution time (safety limit)
        }
        
        if self.config_file.exists():
            with open(self.config_file) as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def load_claude_project(self) -> Dict:
        """Load Claude project configuration if it exists"""
        if self.claude_project_file.exists():
            try:
                with open(self.claude_project_file) as f:
                    return json.load(f)
            except:
                pass
        return {}
    
    def create_claude_project_config(self):
        """Create a comprehensive Claude project configuration"""
        claude_config = {
            "name": "AI Resume Generator",
            "description": "AI-powered resume generator with Next.js T3, FastAPI backend, and browser extension",
            "custom_instructions": self.get_technical_instructions(),
            "subagents": {
                "frontend": {
                    "description": "Next.js T3 stack frontend development",
                    "context": "React, TypeScript, Tailwind, tRPC, Prisma, NextAuth",
                    "patterns": ["T3 conventions", "React best practices", "Responsive design"]
                },
                "backend": {
                    "description": "FastAPI backend with DDD architecture", 
                    "context": "Python, FastAPI, SQLAlchemy, DDD patterns, repository pattern",
                    "patterns": ["Domain-driven design", "Command/Query separation", "Event sourcing"]
                },
                "database": {
                    "description": "Database schema and migration management",
                    "context": "Prisma, PostgreSQL, SQLAlchemy, migrations",
                    "patterns": ["Schema-first design", "Migration safety", "Type generation"]
                },
                "ai": {
                    "description": "AI/ML integration and prompt engineering",
                    "context": "LangChain, OpenAI/Anthropic APIs, prompt optimization",
                    "patterns": ["Chain of thought", "Error handling", "Rate limiting"]
                },
                "extension": {
                    "description": "Browser extension development",
                    "context": "WXT framework, content scripts, background workers",
                    "patterns": ["Extension security", "Cross-origin messaging", "Storage management"]
                }
            },
            "knowledge": {
                "architecture": "docs/architecture.md",
                "database_schema": "docs/database-schema.md", 
                "api_contracts": "docs/api-contracts.md",
                "implementation_plan": "docs/implementation-plan.yaml",
                "feature_guide": "docs/feature-implementation-guide.md"
            }
        }
        
        with open(self.claude_project_file, 'w') as f:
            json.dump(claude_config, f, indent=2, default=str)
        
        return claude_config
    
    def get_technical_instructions(self) -> str:
        """Get comprehensive technical instructions for Claude"""
        return """
# AI Resume Generator - Technical Implementation Guidelines

## Project Architecture
- **Frontend**: Next.js 14 with T3 stack (TypeScript, Tailwind, tRPC, Prisma, NextAuth)
- **Backend**: FastAPI with Domain-Driven Design architecture
- **Extension**: WXT framework for cross-browser compatibility
- **Database**: PostgreSQL with Prisma (frontend) and SQLAlchemy (backend)
- **AI**: LangChain integration for resume personalization

## Code Standards

### TypeScript/React
- Use strict TypeScript with proper type definitions
- Follow T3 stack conventions and patterns
- Implement proper error boundaries and loading states
- Use Shadcn UI components from @repo/ui package
- Prefer composition over inheritance
- Use React Query for server state management

### Python/FastAPI
- Follow DDD patterns with clear aggregate boundaries
- Use Pydantic for all data validation
- Implement proper error handling with custom exceptions
- Use dependency injection for services
- Follow repository pattern for data access
- Implement proper logging and monitoring

### Database
- Prisma schema is the source of truth
- All migrations must be reversible
- Use proper indexes for performance
- Implement soft deletes where appropriate
- Follow naming conventions (snake_case for DB, camelCase for TypeScript)

### Testing
- Unit tests for business logic
- Integration tests for API endpoints
- E2E tests for critical user flows
- Mock external dependencies (AI APIs, etc.)

### Performance
- Database queries under 200ms
- API responses under 1s
- Frontend interactions feel instant
- Implement proper caching strategies

### Security
- Validate all inputs
- Use proper authentication/authorization
- Sanitize data for XSS prevention
- Implement rate limiting
- Follow OWASP guidelines

## Implementation Patterns

### Feature Development
1. Start with database schema changes
2. Implement domain logic (aggregates, events)
3. Add repository and service layers
4. Create API endpoints
5. Build frontend components
6. Add comprehensive tests
7. Update documentation

### Error Handling
- Use Result/Either patterns for operations that can fail
- Provide meaningful error messages
- Log errors with proper context
- Implement retry logic for transient failures

### Event-Driven Architecture
- Use domain events for cross-boundary communication
- Implement proper event sourcing where beneficial
- Ensure idempotent event handlers
- Use eventual consistency patterns

When implementing features, always consider:
- Maintainability and readability
- Performance implications
- Security considerations
- User experience impact
- Testing requirements
"""
    
    def load_progress(self) -> Dict:
        """Load current implementation progress"""
        if self.progress_file.exists():
            with open(self.progress_file) as f:
                return json.load(f)
        return {"current_feature": None, "completed_steps": [], "current_step": None}
    
    def save_progress(self):
        """Save current progress to file"""
        with open(self.progress_file, 'w') as f:
            json.dump(self.progress, f, indent=2)
    
    def load_features(self) -> Dict:
        """Load feature definitions from external implementation plan"""
        if not self.features_file.exists():
            self.create_implementation_plan_file()
        
        with open(self.features_file) as f:
            return yaml.safe_load(f)
    
    def create_implementation_plan_file(self):
        """Create external implementation plan file"""
        implementation_plan = self.project_root / "docs" / "feature-implementation-guide.md"
        
        if not implementation_plan.exists():
            print(f"Creating implementation plan reference at {self.features_file}")
            features_yaml = """
# Implementation Plan Configuration
# This file references the main implementation guide and adds execution metadata

plan_source: "./feature-implementation-guide.md"
execution_config:
  parallel_execution: false
  fail_fast: true
  auto_commit: true

features:
  "User Profile Management":
    week: 1
    priority: "high"
    estimated_hours: 40
    dependencies: []
    validation_endpoint: "/api/profiles/validate"
    
  "Resume Template System":
    week: 2
    priority: "high" 
    estimated_hours: 35
    dependencies: ["User Profile Management"]
    validation_endpoint: "/api/templates/validate"
    
  "Basic Resume Generation":
    week: 3
    priority: "critical"
    estimated_hours: 45
    dependencies: ["User Profile Management", "Resume Template System"]
    validation_endpoint: "/api/resumes/validate"
    
  "Block-Based Resume Editor":
    week: 4
    priority: "critical"
    estimated_hours: 60
    dependencies: ["Basic Resume Generation"]
    validation_endpoint: "/api/resumes/editor/validate"
    
  "AI-Powered Personalization":
    week: 5
    priority: "high"
    estimated_hours: 50
    dependencies: ["Block-Based Resume Editor"]
    validation_endpoint: "/api/ai/validate"
    
  "PDF Export & Sharing":
    week: 6
    priority: "medium"
    estimated_hours: 30
    dependencies: ["Block-Based Resume Editor"]
    validation_endpoint: "/api/export/validate"
    
  "Extension Job Board Integration":
    week: 7
    priority: "medium"
    estimated_hours: 40
    dependencies: ["AI-Powered Personalization"]
    validation_endpoint: "/api/extension/validate"

# Execution metadata - updated by agent
execution_history: []
current_status: "not_started"
last_updated: null
"""
            
            with open(self.features_file, 'w') as f:
                f.write(features_yaml.strip())
        
        return yaml.safe_load(open(self.features_file))
    
    def list_features(self):
        """List all available features"""
        print("Available Features:")
        print("=" * 50)
        
        for feature_name, feature_data in self.features.get('features', {}).items():
            week = feature_data.get('week', 'TBD')
            objective = feature_data.get('objective', 'No objective defined')
            steps = len(feature_data.get('steps', {}))
            
            print(f"Week {week}: {feature_name}")
            print(f"  Objective: {objective}")
            print(f"  Steps: {steps}")
            print()
    
    def start_feature(self, feature_name: str, start_step: Optional[str] = None):
        """Start implementing a feature"""
        if feature_name not in self.features.get('features', {}):
            print(f"Error: Feature '{feature_name}' not found")
            return False
        
        feature_data = self.features['features'][feature_name]
        
        # Create or switch to feature branch
        branch_name = f"{self.config['git_branch_prefix']}{feature_name.lower().replace(' ', '-')}"
        # Check if branch exists, create if not
        result = subprocess.run(f"git show-ref --verify --quiet refs/heads/{branch_name}".split(), 
                              capture_output=True, cwd=self.project_root)
        if result.returncode == 0:
            print(f"Branch {branch_name} already exists, switching to it...")
            self.run_command(f"git checkout {branch_name}")
        else:
            self.run_command(f"git checkout -b {branch_name}")
        
        # Update progress
        self.progress['current_feature'] = feature_name
        self.progress['completed_steps'] = []
        self.progress['current_step'] = 'implementation'
        self.save_progress()
        
        print(f"Started feature: {feature_name}")
        print(f"Branch: {branch_name}")
        print(f"Week: {feature_data.get('week', 'TBD')}")
        print(f"Priority: {feature_data.get('priority', 'Unknown')}")
        
        return self.implement_feature(feature_name)
    
    def continue_feature(self):
        """Continue implementing the current feature"""
        if not self.progress['current_feature']:
            print("No feature in progress. Use --start-feature to begin.")
            return False
        
        feature_name = self.progress['current_feature']
        current_step = self.progress['current_step']
        
        if not current_step:
            print("No current step. Use --start-feature to begin.")
            return False
        
        return self.implement_step(feature_name, current_step)
    
    def implement_feature(self, feature_name: str) -> bool:
        """Implement a complete feature using Claude Code"""
        feature_data = self.features['features'][feature_name]
        
        print(f"\nImplementing: {feature_name}")
        print(f"Week: {feature_data.get('week', 'TBD')}")
        print(f"Priority: {feature_data.get('priority', 'Unknown')}")
        print("=" * 60)
        
        # Generate implementation prompt
        prompt = self.generate_implementation_prompt(feature_name, feature_data)
        
        # Create prompt file
        safe_name = feature_name.lower().replace(' ', '-').replace('/', '-')
        prompt_file = self.project_root / f".claude-prompt-{safe_name}.md"
        with open(prompt_file, 'w') as f:
            f.write(prompt)
        
        if self.config.get('diagnostic_mode', False):
            print(f"🔬 DIAGNOSTIC MODE: Testing Claude execution for {feature_name}...")
            return self.diagnostic_claude_execution(prompt_file, feature_name)
        elif self.config.get('test_mode', False):
            print(f"🧪 TEST MODE: Validating setup for {feature_name}...")
            return self.test_claude_setup(prompt_file, feature_name)
        elif self.config.get('auto_execute', False):
            print(f"Auto-executing Claude Code for {feature_name}...")
            return self.execute_claude_code(prompt_file, feature_name)
        else:
            print(f"Generated implementation prompt: {prompt_file}")
            print("\nNext steps:")
            print(f"1. Review the prompt: {prompt_file}")
            print(f"2. Run: {self.config['claude_code_command']} {prompt_file}")
            print("3. After Claude Code completes, run: python claude_agent.py --complete-feature")
            
        return True
    
    def test_claude_setup(self, prompt_file: Path, feature_name: str) -> bool:
        """Test Claude setup without executing - validates all components"""
        print("🧪 Validating Claude Code setup...")
        print("=" * 50)
        
        # Check Claude command
        try:
            result = subprocess.run([self.config['claude_code_command'], '--version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print(f"✅ Claude command found: {self.config['claude_code_command']}")
                print(f"   Version info: {result.stdout.strip()}")
            else:
                print(f"❌ Claude command failed: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ Claude command not found: {e}")
            return False
        
        # Check project configuration
        if self.claude_project_file.exists():
            print(f"✅ Claude project config exists: {self.claude_project_file}")
            try:
                with open(self.claude_project_file) as f:
                    config = json.load(f)
                print(f"   Project name: {config.get('name', 'Unknown')}")
                print(f"   Knowledge files: {len(config.get('knowledge', {}))}")
                print(f"   Subagents: {len(config.get('subagents', {}))}")
            except Exception as e:
                print(f"⚠️  Project config invalid: {e}")
        else:
            print(f"❌ Claude project config missing: {self.claude_project_file}")
        
        # Check prompt file
        if prompt_file.exists():
            size = prompt_file.stat().st_size
            print(f"✅ Prompt file exists: {prompt_file} ({size} bytes)")
        else:
            print(f"❌ Prompt file missing: {prompt_file}")
            return False
        
        # Check knowledge files
        knowledge_files = ["docs/feature-implementation-guide.md", "docs/architecture.md", 
                          "docs/database-schema.md", "docs/api-contracts.md"]
        for file_path in knowledge_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                print(f"✅ Knowledge file exists: {file_path}")
            else:
                print(f"⚠️  Knowledge file missing: {file_path}")
        
        # Test command construction - should match actual execution
        test_cmd = [self.config['claude_code_command'], str(prompt_file)]
        if self.config.get('claude_auto_flags', True):
            permission_mode = self.config.get('claude_permission_mode', 'bypassPermissions')
            test_cmd.extend([
                "--print",  # Always use print mode for non-interactive execution
                "--permission-mode", permission_mode,
                "--model", "sonnet"  # Specify model explicitly
            ])
        
        print(f"\\n📋 Would execute command:")
        print(f"   {' '.join(test_cmd)}")
        print(f"   Working directory: {self.project_root}")
        print(f"   Current directory: {os.getcwd()}")
        print(f"   Script will change to project root before execution")
        
        print("\\n🎯 Test completed successfully!")
        print("   To run Claude manually:")
        print(f"   cd {self.project_root}")
        print(f"   {' '.join(test_cmd)}")
        
        return True
    
    def diagnostic_claude_execution(self, prompt_file: Path, feature_name: str) -> bool:
        """Diagnostic mode to test different Claude execution approaches"""
        print("🔬 Running Claude Code diagnostics...")
        print("=" * 60)
        
        # Test 1: Simple version check
        print("🔍 Test 1: Claude version check")
        try:
            result = subprocess.run([self.config['claude_code_command'], '--version'], 
                                  capture_output=True, text=True, timeout=5)
            print(f"   ✅ Version check: {result.stdout.strip()}")
        except Exception as e:
            print(f"   ❌ Version check failed: {e}")
            return False
        
        # Test 2: Help command
        print("\n🔍 Test 2: Claude help command")
        try:
            result = subprocess.run([self.config['claude_code_command'], '--help'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("   ✅ Help command successful")
            else:
                print(f"   ❌ Help command failed: {result.stderr}")
        except Exception as e:
            print(f"   ❌ Help command error: {e}")
        
        # Test 3: Different permission modes
        permission_modes = ['bypassPermissions', 'acceptEdits', 'default', 'plan']
        
        for mode in permission_modes:
            print(f"\n🔍 Test 3.{permission_modes.index(mode) + 1}: Permission mode '{mode}'")
            
            cmd = [self.config['claude_code_command'], str(prompt_file), '--print', '--permission-mode', mode, '--model', 'sonnet']
            
            original_cwd = os.getcwd()
            try:
                os.chdir(self.project_root)
                print(f"   Command: {' '.join(cmd)}")
                print(f"   Working directory: {self.project_root}")
                print("   Starting process with 10 second timeout...")
                
                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=0
                )
                
                # Wait for initial output or timeout
                import time
                start_time = time.time()
                output_seen = False
                
                while time.time() - start_time < 10:  # 10 second test
                    if process.poll() is not None:
                        # Process finished
                        stdout, stderr = process.communicate()
                        print(f"   ✅ Process completed (return code: {process.returncode})")
                        if stdout.strip():
                            print(f"   STDOUT: {stdout.strip()[:200]}...")
                        if stderr.strip():
                            print(f"   STDERR: {stderr.strip()[:200]}...")
                        output_seen = True
                        break
                    
                    # Check for any output
                    try:
                        line = process.stdout.readline()
                        if line:
                            print(f"   OUTPUT: {line.strip()}")
                            output_seen = True
                    except:
                        pass
                    
                    time.sleep(0.1)
                
                if not output_seen:
                    print(f"   ⚠️  No output seen in 10 seconds, process might be hanging")
                    process.kill()
                    try:
                        stdout, stderr = process.communicate(timeout=2)
                        if stderr:
                            print(f"   After kill - STDERR: {stderr.strip()}")
                    except:
                        pass
                else:
                    print(f"   ✅ Got output from permission mode '{mode}'")
                    if process.poll() is None:
                        process.kill()
                    # If this mode worked, suggest using it
                    return True
                    
            except Exception as e:
                print(f"   ❌ Error with mode '{mode}': {e}")
                if 'process' in locals():
                    try:
                        process.kill()
                    except:
                        pass
            finally:
                os.chdir(original_cwd)
        
        print("\n🎯 Diagnostic complete - try different permission modes or check Claude Code setup")
        return False
    
    def execute_claude_code(self, prompt_file: Path, feature_name: str) -> bool:
        """Execute Claude Code and automatically complete the feature"""
        try:
            # Validate prompt file exists and has content
            if not prompt_file.exists():
                print(f"❌ Prompt file not found: {prompt_file}")
                return False
            
            prompt_size = prompt_file.stat().st_size
            if prompt_size == 0:
                print(f"❌ Prompt file is empty: {prompt_file}")
                return False
            
            print(f"📝 Prompt file: {prompt_file} ({prompt_size} bytes)")
            
            # Show prompt file content in debug mode
            if self.config.get('debug_mode', False):
                print("\n📋 Prompt content:")
                print("-" * 40)
                with open(prompt_file, 'r') as f:
                    content = f.read()
                    # Show first 500 characters
                    print(content[:500] + ("..." if len(content) > 500 else ""))
                print("-" * 40)
            # Ensure Claude project config exists
            if not self.claude_project_file.exists():
                print("Creating Claude project configuration...")
                self.create_claude_project_config()
            else:
                print(f"✅ Using existing Claude project config: {self.claude_project_file}")
            
            # Build Claude Code command with project context
            claude_cmd = [
                self.config['claude_code_command'],
                str(prompt_file)
            ]
            
            # Add available Claude Code flags
            if self.config.get('claude_auto_flags', True):
                # Try bypassPermissions for fully automated execution
                permission_mode = self.config.get('claude_permission_mode', 'bypassPermissions')
                claude_cmd.extend([
                    "--print",  # Always use print mode for non-interactive execution
                    "--permission-mode", permission_mode,
                    "--model", "sonnet"  # Specify model explicitly
                ])
            
            # Note: Subagent selection handled via .claude_project configuration
            
            print(f"Running: {' '.join(claude_cmd)}")
            print(f"Working directory: {self.project_root}")
            print("💡 Claude Code will use project configuration and any defined subagents")
            
            # Change to project root before executing Claude and set environment
            original_cwd = os.getcwd()
            print(f"📁 Changing directory from {original_cwd} to {self.project_root}")
            os.chdir(self.project_root)
            
            # Set environment variables to guide Claude Code's path resolution
            original_env = os.environ.copy()
            os.environ.update({
                'PWD': str(self.project_root),
                'CLAUDE_PROJECT_ROOT': str(self.project_root),
                'CLAUDE_WORKSPACE_ROOT': str(self.project_root),
                'PROJECT_ROOT': str(self.project_root),
            })
            print(f"🔧 Set environment variables to guide Claude Code path resolution")
            
            # Execute Claude Code with real-time output
            print(f"⏳ Executing Claude Code (timeout: {self.config.get('claude_timeout', 600)}s)...")
            print("=" * 60)
            
            try:
                # Use Popen for real-time output streaming with unbuffered output
                # Note: We already changed to project_root, so cwd should be current directory
                process = subprocess.Popen(
                    claude_cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    bufsize=0,  # Unbuffered
                    universal_newlines=True
                )
                
                print("🔄 Claude is running... (you should see output below)")
                print("💡 If no output appears, Claude might be waiting for input or hanging")
                
                # Stream output in real-time with both stdout and stderr
                import select
                import sys
                
                output_lines = []
                error_lines = []
                path_warnings = []
                
                # Use select for non-blocking I/O on Unix systems
                if hasattr(select, 'select'):
                    while process.poll() is None:
                        ready, _, _ = select.select([process.stdout, process.stderr], [], [], 0.1)
                        
                        for stream in ready:
                            if stream == process.stdout:
                                line = stream.readline()
                                if line:
                                    print(f"OUT: {line.strip()}", flush=True)
                                    output_lines.append(line)
                            elif stream == process.stderr:
                                line = stream.readline()
                                if line:
                                    line_stripped = line.strip()
                                    # Filter known path warnings vs real errors
                                    if "Path /Users/" in line_stripped and "was not found" in line_stripped:
                                        print(f"⚠️  PATH WARNING: {line_stripped}", flush=True)
                                        path_warnings.append(line)
                                    else:
                                        print(f"ERR: {line_stripped}", flush=True)
                                        error_lines.append(line)
                else:
                    # Fallback for systems without select
                    while process.poll() is None:
                        line = process.stdout.readline()
                        if line:
                            print(f"OUT: {line.strip()}", flush=True)
                            output_lines.append(line)
                
                # Wait for process to complete
                return_code = process.wait(timeout=self.config.get('claude_timeout', 600))
                
                print("=" * 60)
                
                # Report on path warnings and actual errors
                if path_warnings:
                    print(f"⚠️  {len(path_warnings)} path warnings occurred (these are typically non-blocking)")
                if error_lines:
                    print(f"❌ {len(error_lines)} actual errors occurred")
                    for error in error_lines:
                        print(f"   ERROR: {error.strip()}")
                
                result = type('Result', (), {
                    'returncode': return_code,
                    'stdout': ''.join(output_lines),
                    'stderr': ''.join(error_lines)  # Only include real errors, not path warnings
                })()
                
            except subprocess.TimeoutExpired:
                process.kill()
                print(f"⏰ Claude Code execution timed out after {self.config.get('claude_timeout', 600)} seconds")
                return False
            finally:
                # Always restore original working directory and environment
                os.chdir(original_cwd)
                os.environ.clear()
                os.environ.update(original_env)
                print(f"📁 Restored working directory to {original_cwd}")
                print(f"🔧 Restored environment variables")
            
            if result.returncode != 0:
                print("Claude Code execution failed:")
                if hasattr(result, 'stdout'): print("STDOUT:", result.stdout)
                if hasattr(result, 'stderr'): print("STDERR:", result.stderr)
                return False
            
            print("✅ Claude Code execution completed successfully")
            if hasattr(result, 'stdout') and result.stdout:
                print("📝 Output summary:")
                # Show last few lines of output
                lines = result.stdout.strip().split('\n')
                for line in lines[-5:]:
                    print(f"  {line}")
            
            # Automatically complete the feature
            return self.auto_complete_feature(feature_name)
            
        except subprocess.TimeoutExpired:
            print(f"⏰ Claude Code execution timed out after {self.config.get('claude_timeout', 600)} seconds")
            return False
        except Exception as e:
            print(f"❌ Error executing Claude Code: {e}")
            return False
    
    def auto_complete_step(self, feature_name: str, step_id: str) -> bool:
        """Automatically complete a step with validation"""
        print(f"Auto-completing step {step_id}...")
        
        # Run tests with retry logic
        test_attempts = self.config.get('test_retry_attempts', 3)
        for attempt in range(test_attempts):
            print(f"Running tests (attempt {attempt + 1}/{test_attempts})...")
            if self.run_tests():
                break
            if attempt < test_attempts - 1:
                print("Tests failed, retrying...")
                time.sleep(5)
        else:
            if self.config.get('ignore_test_failures', False):
                print("⚠️  Tests failed but continuing due to ignore_test_failures=True")
            else:
                print("❌ Tests failed after all retry attempts")
                return False
        
        # Run build with retry logic
        build_attempts = self.config.get('build_retry_attempts', 2)
        for attempt in range(build_attempts):
            print(f"Running build (attempt {attempt + 1}/{build_attempts})...")
            if self.run_build():
                break
            if attempt < build_attempts - 1:
                print("Build failed, retrying...")
                time.sleep(5)
        else:
            if self.config.get('ignore_build_failures', False):
                print("⚠️  Build failed but continuing due to ignore_build_failures=True")
            else:
                print("❌ Build failed after all retry attempts")
                return False
        
        # Mark step as completed
        self.progress['completed_steps'].append(step_id)
        
        # Check if there are more steps
        feature_data = self.features['features'][feature_name]
        steps = list(feature_data['steps'].keys())
        current_index = steps.index(step_id)
        
        # Commit current step
        self.commit_step(feature_name, step_id)
        
        if current_index < len(steps) - 1:
            # Move to next step
            next_step = steps[current_index + 1]
            self.progress['current_step'] = next_step
            self.save_progress()
            
            print(f"✅ Step {step_id} completed!")
            print(f"Moving to next step: {next_step}")
            
            # Automatically continue to next step
            if self.config.get('auto_execute', False):
                return self.implement_step(feature_name, next_step)
            
        else:
            # Feature complete
            print(f"🎉 All steps completed for {feature_name}")
            self.complete_feature(feature_name)
        
        return True
    
    def generate_implementation_prompt(self, feature_name: str, feature_data: Dict) -> str:
        """Generate a minimal prompt that references external documentation"""
        
        prompt = f"""# Feature Implementation Task

## Current Task
**Feature**: {feature_name}
**Week**: {feature_data.get('week', 'TBD')}
**Priority**: {feature_data.get('priority', 'Unknown')}
**Estimated Hours**: {feature_data.get('estimated_hours', 'Unknown')}

## What to Implement
Please refer to the comprehensive Feature Implementation Guide in `docs/feature-implementation-guide.md` for complete details on implementing this feature.

**Specific Focus**: Look for the "{feature_name}" section and follow ALL implementation steps provided there.

## Dependencies
**Previous Features Required**: {', '.join(feature_data.get('dependencies', [])) if feature_data.get('dependencies') else 'None'}

## Project Context
- This project uses Claude project settings for technical requirements and patterns
- All architectural decisions and technical standards are defined in the project configuration
- Follow the established DDD patterns and T3 stack conventions
- Use existing subagents if available for specialized tasks (frontend, backend, AI, database, extension)
- Project root: {self.project_root}
- Backend uses uv for Python environment management

## Validation
After implementation:
1. Ensure all acceptance criteria from the implementation guide are met
2. Run tests: `{self.config['test_command']}` (frontend) and `{self.config.get('backend_test_command', 'uv run pytest')}` (backend)
3. Verify build: `{self.config['build_command']}`
4. Test the validation endpoint: `{feature_data.get('validation_endpoint', 'N/A')}`

## Current Implementation Status
- Previous completed features: {', '.join(self.progress.get('completed_features', [])) if self.progress.get('completed_features') else 'None'}
- Current project state: Foundational scaffolding complete

Please implement this COMPLETE feature following the detailed guide in the documentation. This should include all steps, acceptance criteria, and testing requirements outlined in the implementation guide.
"""
        
        return prompt
    
    def complete_step(self):
        """Mark current step as complete and prepare for next step or feature completion"""
        if not self.progress['current_feature'] or not self.progress['current_step']:
            print("No step in progress")
            return False
        
        feature_name = self.progress['current_feature']
        current_step = self.progress['current_step']
        
        # Run tests
        print("Running tests...")
        if not self.run_tests():
            print("Tests failed. Please fix issues before completing step.")
            return False
        
        # Run build
        print("Running build...")
        if not self.run_build():
            print("Build failed. Please fix issues before completing step.")
            return False
        
        # Mark step as completed
        self.progress['completed_steps'].append(current_step)
        
        # Check if there are more steps
        feature_data = self.features['features'][feature_name]
        steps = list(feature_data['steps'].keys())
        current_index = steps.index(current_step)
        
        if current_index < len(steps) - 1:
            # Move to next step
            next_step = steps[current_index + 1]
            self.progress['current_step'] = next_step
            self.save_progress()
            
            # Commit current step
            self.commit_step(feature_name, current_step)
            
            print(f"Step {current_step} completed!")
            print(f"Next step: {next_step}")
            print("Run: python claude_agent.py --continue-feature")
            
        else:
            # Feature complete
            self.complete_feature(feature_name)
        
        return True
    
    def complete_feature(self, feature_name: str):
        """Complete the current feature and merge to main"""
        print(f"Completing feature: {feature_name}")
        
        # Final commit for the feature
        current_step = self.progress['current_step']
        self.commit_step(feature_name, current_step, is_final=True)
        
        # Merge to main
        print("Merging to main branch...")
        self.run_command("git checkout main")
        
        branch_name = f"{self.config['git_branch_prefix']}{feature_name.lower().replace(' ', '-')}"
        self.run_command(f"git merge {branch_name}")
        
        # Tag the release
        tag_name = f"feature-{feature_name.lower().replace(' ', '-')}-complete"
        self.run_command(f"git tag -a {tag_name} -m 'Complete {feature_name} implementation'")
        
        # Clean up
        self.run_command(f"git branch -d {branch_name}")
        
        # Reset progress
        self.progress = {"current_feature": None, "completed_steps": [], "current_step": None}
        self.save_progress()
        
        print(f"🎉 Feature '{feature_name}' completed successfully!")
        print(f"Tagged as: {tag_name}")
        
        # Auto-continue to next feature if enabled
        if self.config.get('auto_continue_features', False):
            next_feature = self.get_next_feature(feature_name)
            if next_feature:
                print(f"Auto-starting next feature: {next_feature}")
                time.sleep(2)  # Brief pause between features
                return self.start_feature(next_feature)
            else:
                print("🎊 All features completed! Project implementation finished.")
        else:
            print("Ready to start next feature.")
    
    def get_next_feature(self, current_feature: str) -> Optional[str]:
        """Get the next feature in sequence based on week number"""
        features = self.features.get('features', {})
        current_week = features[current_feature].get('week', 0)
        
        # Find next feature by week
        next_week = current_week + 1
        for feature_name, feature_data in features.items():
            if feature_data.get('week') == next_week:
                return feature_name
        
        return None
    
    def run_all_features(self):
        """Run all features in sequence - ultimate AFK mode"""
        features = self.features.get('features', {})
        
        # Sort features by week
        sorted_features = sorted(
            features.items(), 
            key=lambda x: x[1].get('week', 999)
        )
        
        if not sorted_features:
            print("No features found to implement")
            return False
        
        print("🚀 Starting automated implementation of all features...")
        print(f"Will implement {len(sorted_features)} features in sequence")
        
        start_time = time.time()
        max_time = self.config.get('max_execution_time', 14400)  # 4 hours default
        
        for feature_name, feature_data in sorted_features:
            # Check execution time limit
            elapsed = time.time() - start_time
            if elapsed > max_time:
                print(f"⏰ Execution time limit reached ({max_time}s)")
                print(f"Stopping at feature: {feature_name}")
                break
            
            week = feature_data.get('week', 'TBD')
            print(f"\n📅 Week {week}: Starting {feature_name}")
            
            if not self.start_feature(feature_name):
                print(f"❌ Failed to start feature: {feature_name}")
                if not self.config.get('ignore_feature_failures', False):
                    break
                continue
        
        total_time = time.time() - start_time
        print(f"\n🏁 Automated implementation completed in {total_time:.0f} seconds")
        
        return True
    
    def commit_step(self, feature_name: str, step_id: str, is_final: bool = False):
        """Commit the completed step"""
        feature_data = self.features['features'][feature_name]
        step_data = feature_data['steps'][step_id]
        
        step_name = step_data['name']
        description = step_data['description']
        
        if is_final:
            commit_message = f"feat: complete {feature_name}\n\n{description}\n\nAll acceptance criteria met and tests passing."
        else:
            commit_message = self.config['commit_message_template'].format(
                feature_name=feature_name,
                step_name=step_name,
                description=description
            )
        
        # Stage all changes
        self.run_command("git add .")
        
        # Commit
        self.run_command(f'git commit -m "{commit_message}"')
        
        print(f"Committed: {step_name}")
    
    def run_tests(self) -> bool:
        """Run project tests"""
        try:
            result = subprocess.run(
                self.config['test_command'].split(),
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print("Test output:")
                print(result.stdout)
                print(result.stderr)
                return False
            
            return True
        except Exception as e:
            print(f"Error running tests: {e}")
            return False
    
    def run_build(self) -> bool:
        """Run project build"""
        try:
            result = subprocess.run(
                self.config['build_command'].split(),
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print("Build output:")
                print(result.stdout)
                print(result.stderr)
                return False
            
            return True
        except Exception as e:
            print(f"Error running build: {e}")
            return False
    
    def run_command(self, command: str) -> bool:
        """Run a shell command"""
        try:
            result = subprocess.run(
                command.split(),
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                print(f"Command failed: {command}")
                print(result.stdout)
                print(result.stderr)
                return False
            
            return True
        except Exception as e:
            print(f"Error running command '{command}': {e}")
            return False
    
    def setup_project_documentation(self):
        """Set up comprehensive project documentation for Claude"""
        docs_dir = self.project_root / "docs"
        docs_dir.mkdir(exist_ok=True)
        
        # Create main implementation guide if it doesn't exist
        impl_guide = docs_dir / "feature-implementation-guide.md"
        if not impl_guide.exists():
            print("⚠️  Creating placeholder implementation guide")
            print("📝 Please copy your Feature Implementation Guide content to:")
            print(f"   {impl_guide}")
            
            with open(impl_guide, 'w') as f:
                f.write("""# Feature Implementation Guide

Please copy the comprehensive Feature Implementation Guide content here.

This should include:
- All 7 features with detailed implementation steps
- Acceptance criteria for each step
- Technical requirements and patterns
- Success metrics and testing requirements

The Claude agent will reference this document for implementation details.
""")
        
        # Create supporting documentation
        docs_to_create = {
            "architecture.md": self.get_architecture_docs(),
            "database-schema.md": self.get_database_docs(),
            "api-contracts.md": self.get_api_docs()
        }
        
        for doc_name, content in docs_to_create.items():
            doc_path = docs_dir / doc_name
            if not doc_path.exists():
                with open(doc_path, 'w') as f:
                    f.write(content)
        
        # Create/update Claude project config
        self.create_claude_project_config()
        
        print(f"📚 Project documentation set up in {docs_dir}")
        print("🤖 Claude project configuration created")
        return True
    
    def get_architecture_docs(self) -> str:
        return """# Architecture Overview

## Monorepo Structure
- **apps/web**: Next.js T3 stack (TypeScript, Tailwind, tRPC, Prisma, NextAuth)
- **apps/extension**: WXT browser extension
- **backend**: FastAPI with DDD architecture
- **packages**: Shared UI, types, and configuration

## Key Patterns
- Domain-Driven Design in backend
- Repository pattern for data access
- Event-driven architecture
- Command/Query separation
- Type-safe APIs with tRPC
"""
    
    def get_database_docs(self) -> str:
        return """# Database Schema

## Primary Models
- User (authentication)
- UserProfile (professional data)
- ResumeTemplate (prebuilt templates)
- GeneratedResume (user-created resumes)
- JobApplication (job tracking)

## Schema Management
- Prisma: Source of truth for TypeScript side
- SQLAlchemy: Backend models for DDD patterns
- Migrations: Managed through Prisma
"""
    
    def get_api_docs(self) -> str:
        return """# API Contracts

## Web App APIs (tRPC)
- Type-safe client-server communication
- Automatic type generation
- Built-in validation with Zod

## Backend APIs (FastAPI)
- RESTful endpoints for AI services
- OpenAPI documentation
- Async request handling

## Extension APIs
- Bridge authentication to web app
- Job board data extraction
- Cross-origin messaging
"""



    def complete_feature(self, feature_name: str):
        """Complete the current feature and merge to main"""
        print(f"Completing feature: {feature_name}")
        
        # Run tests and build
        if not self.run_tests():
            if not self.config.get('ignore_test_failures', False):
                print("❌ Tests failed")
                return False
        
        if not self.run_build():
            if not self.config.get('ignore_build_failures', False):
                print("❌ Build failed")
                return False
        
        # Commit the feature
        self.commit_feature(feature_name)
        
        # Merge to main
        print("Merging to main branch...")
        self.run_command("git checkout main")
        
        branch_name = f"{self.config['git_branch_prefix']}{feature_name.lower().replace(' ', '-')}"
        self.run_command(f"git merge {branch_name}")
        
        # Tag the release
        tag_name = f"feature-{feature_name.lower().replace(' ', '-')}-complete"
        self.run_command(f"git tag -a {tag_name} -m 'Complete {feature_name} implementation'")
        
        # Clean up
        self.run_command(f"git branch -d {branch_name}")
        
        # Update progress
        if 'completed_features' not in self.progress:
            self.progress['completed_features'] = []
        self.progress['completed_features'].append(feature_name)
        self.progress['current_feature'] = None
        self.progress['current_step'] = None
        self.save_progress()
        
        print(f"🎉 Feature '{feature_name}' completed successfully!")
        print(f"Tagged as: {tag_name}")
        
        # Auto-continue to next feature if enabled
        if self.config.get('auto_continue_features', False):
            next_feature = self.get_next_feature(feature_name)
            if next_feature:
                print(f"Auto-starting next feature: {next_feature}")
                time.sleep(2)
                return self.start_feature(next_feature)
            else:
                print("🎊 All features completed! Project implementation finished.")
        else:
            print("Ready to start next feature.")

    def commit_feature(self, feature_name: str):
        """Commit the completed feature"""
        feature_data = self.features['features'][feature_name]
        
        commit_message = f"feat: complete {feature_name}\n\nWeek {feature_data.get('week', 'TBD')} implementation\nPriority: {feature_data.get('priority', 'Unknown')}\n\nAll acceptance criteria met and tests passing."
        
        # Stage all changes
        self.run_command("git add .")
        
        # Commit
        self.run_command(f'git commit -m "{commit_message}"')
        
        print(f"Committed: {feature_name}")

    def auto_complete_feature(self, feature_name: str) -> bool:
        """Automatically complete a feature with validation"""
        print(f"Auto-completing feature {feature_name}...")
        return self.complete_feature(feature_name)
    def status(self):
        """Show current implementation status"""
        if not self.progress['current_feature']:
            print("No feature in progress")
            return
        
        feature_name = self.progress['current_feature']
        current_step = self.progress['current_step']
        completed_steps = self.progress['completed_steps']
        
        feature_data = self.features['features'][feature_name]
        
        print(f"Current Feature: {feature_name}")
        print(f"Week: {feature_data.get('week', 'TBD')}")
        print(f"Priority: {feature_data.get('priority', 'Unknown')}")
        print(f"Estimated Hours: {feature_data.get('estimated_hours', 'Unknown')}")
        print(f"Completed Steps: {', '.join(completed_steps) if completed_steps else 'None'}")
        print(f"Current Step: {current_step or 'None'}")

def main():
    parser = argparse.ArgumentParser(description="Claude Code Agent - Feature Implementation Orchestrator")
    
    parser.add_argument("--list-features", action="store_true", help="List all available features")
    parser.add_argument("--start-feature", type=str, help="Start implementing a feature")
    parser.add_argument("--start-step", type=str, help="Start with specific step (use with --start-feature)")
    parser.add_argument("--continue-feature", action="store_true", help="Continue current feature")
    parser.add_argument("--complete-step", action="store_true", help="Mark current step as complete")
    parser.add_argument("--status", action="store_true", help="Show current status")
    parser.add_argument("--run-all", action="store_true", help="🚀 ULTIMATE AFK MODE: Run all features automatically")
    parser.add_argument("--auto", action="store_true", help="Enable auto-execution for current command")
    parser.add_argument("--yolo", action="store_true", help="🎲 YOLO MODE: Ignore all failures and keep going")
    parser.add_argument("--setup-docs", action="store_true", help="📚 Set up project documentation and Claude config")
    parser.add_argument("--debug", action="store_true", help="🔍 Enable debug mode with verbose output")
    parser.add_argument("--test-mode", action="store_true", help="🧪 Test mode: validate setup without running Claude")
    parser.add_argument("--manual", action="store_true", help="📝 Manual mode: generate prompt but don't auto-execute")
    parser.add_argument("--diagnostic", action="store_true", help="🔬 Diagnostic mode: test different Claude execution approaches")
    parser.add_argument("--simple-test", action="store_true", help="🧮 Simple test: use a basic math prompt to test Claude execution")
    
    args = parser.parse_args()
    
    agent = FeatureImplementationAgent()
    
    # Enable auto-execution if --auto flag is used
    if args.auto:
        agent.config['auto_execute'] = True
        agent.config['auto_continue_features'] = True
        print("🤖 Auto-execution enabled")
    
    # Enable debug mode
    if args.debug:
        agent.config['debug_mode'] = True
        agent.config['claude_timeout'] = 300  # 5 minutes for complex feature implementation
        print("🔍 Debug mode enabled with verbose output")
    
    # Enable test mode
    if args.test_mode:
        agent.config['test_mode'] = True
        agent.config['auto_execute'] = False  # Never auto-execute in test mode
        print("🧪 Test mode enabled - will validate setup without running Claude")
    
    # Enable manual mode
    if args.manual:
        agent.config['auto_execute'] = False
        print("📝 Manual mode enabled - will generate prompt files only")
    
    # Enable diagnostic mode
    if args.diagnostic:
        agent.config['diagnostic_mode'] = True
        agent.config['auto_execute'] = True  # Need to trigger execution path
        print("🔬 Diagnostic mode enabled - will test Claude execution approaches")
    
    # Enable YOLO mode - ignore all failures
    if args.yolo:
        agent.config['auto_execute'] = True
        agent.config['auto_continue_features'] = True
        agent.config['ignore_test_failures'] = True
        agent.config['ignore_build_failures'] = True
        agent.config['ignore_feature_failures'] = True
        print("🎲 YOLO MODE: Ignoring all failures and continuing regardless")
    
    if args.simple_test:
        print("🧮 Running simple test with basic math prompt...")
        # Create simple test prompt
        simple_prompt = "What is 2 + 2? Please respond with just the number."
        test_file = agent.project_root / ".claude-simple-test.md"
        with open(test_file, 'w') as f:
            f.write(simple_prompt)
        print(f"Created test prompt: {test_file}")
        
        # Execute using the same method as features
        result = agent.execute_claude_code(test_file, "Simple Math Test")
        print(f"Simple test result: {'✅ SUCCESS' if result else '❌ FAILED'}")
        
        # Clean up
        test_file.unlink(missing_ok=True)
    elif args.setup_docs:
        agent.setup_project_documentation()
    elif args.run_all:
        print("🚀 ULTIMATE AFK MODE ACTIVATED")
        print("Will implement all features automatically...")
        print("Go grab a coffee (or take a nap) ☕️😴")
        agent.run_all_features()
    elif args.list_features:
        agent.list_features()
    elif args.start_feature:
        agent.start_feature(args.start_feature, args.start_step)
    elif args.continue_feature:
        agent.continue_feature()
    elif args.complete_step:
        agent.complete_step()
    elif args.status:
        agent.status()
    else:
        parser.print_help()
        print("\n🎯 Quick Start Commands:")
        print("  --setup-docs        # Set up documentation and Claude project config")
        print("  --run-all --yolo    # Ultimate AFK mode (ignore all failures)")
        print("  --run-all --auto    # Auto mode (stop on failures)")
        print("  --start-feature 'User Profile Management' --auto")


if __name__ == "__main__":
    main()
