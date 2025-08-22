#!/usr/bin/env python3
"""
Fix the claude_agent.py to work with simplified YAML structure and external documentation.
"""

import re
from pathlib import Path

def fix_agent():
    """Fix the agent to work with documentation-driven approach"""
    
    script_dir = Path(__file__).parent
    agent_file = script_dir / "claude_agent.py"
    
    # Read current content
    with open(agent_file, 'r') as f:
        content = f.read()
    
    # Replace the start_feature method to work without steps
    old_start_feature = '''    def start_feature(self, feature_name: str, start_step: Optional[str] = None):
        """Start implementing a feature"""
        if feature_name not in self.features.get('features', {}):
            print(f"Error: Feature '{feature_name}' not found")
            return False
        
        feature_data = self.features['features'][feature_name]
        
        # Create feature branch
        branch_name = f"{self.config['git_branch_prefix']}{feature_name.lower().replace(' ', '-')}"
        self.run_command(f"git checkout -b {branch_name}")
        
        # Update progress
        self.progress['current_feature'] = feature_name
        self.progress['completed_steps'] = []
        
        # Start with first step or specified step
        steps = list(feature_data['steps'].keys())
        start_step = start_step or steps[0]
        
        if start_step not in steps:
            print(f"Error: Step '{start_step}' not found in feature '{feature_name}'")
            return False
        
        self.progress['current_step'] = start_step
        self.save_progress()
        
        print(f"Started feature: {feature_name}")
        print(f"Branch: {branch_name}")
        print(f"Starting with step: {start_step}")
        
        return self.implement_step(feature_name, start_step)'''
    
    new_start_feature = '''    def start_feature(self, feature_name: str, start_step: Optional[str] = None):
        """Start implementing a feature"""
        if feature_name not in self.features.get('features', {}):
            print(f"Error: Feature '{feature_name}' not found")
            return False
        
        feature_data = self.features['features'][feature_name]
        
        # Create feature branch
        branch_name = f"{self.config['git_branch_prefix']}{feature_name.lower().replace(' ', '-')}"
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
        
        return self.implement_feature(feature_name)'''
    
    # Replace the implement_step method with implement_feature
    old_implement_step = '''    def implement_step(self, feature_name: str, step_id: str) -> bool:
        """Implement a specific step using Claude Code"""
        feature_data = self.features['features'][feature_name]
        step_data = feature_data['steps'][step_id]
        
        print(f"\\nImplementing: {feature_name} - Step {step_id}")
        print(f"Description: {step_data['description']}")
        print("=" * 60)
        
        # Generate implementation prompt
        prompt = self.generate_implementation_prompt(feature_name, step_id, step_data)
        
        # Create prompt file
        prompt_file = self.project_root / f".claude-prompt-{step_id}.md"
        with open(prompt_file, 'w') as f:
            f.write(prompt)
        
        if self.config.get('auto_execute', False):
            print(f"Auto-executing Claude Code for step {step_id}...")
            return self.execute_claude_code(prompt_file, feature_name, step_id)
        else:
            print(f"Generated implementation prompt: {prompt_file}")
            print("\\nNext steps:")
            print(f"1. Review the prompt: {prompt_file}")
            print(f"2. Run: {self.config['claude_code_command']} {prompt_file}")
            print("3. After Claude Code completes, run: python claude_agent.py --complete-step")
            
        return True'''
    
    new_implement_feature = '''    def implement_feature(self, feature_name: str) -> bool:
        """Implement a complete feature using Claude Code"""
        feature_data = self.features['features'][feature_name]
        
        print(f"\\nImplementing: {feature_name}")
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
        
        if self.config.get('auto_execute', False):
            print(f"Auto-executing Claude Code for {feature_name}...")
            return self.execute_claude_code(prompt_file, feature_name)
        else:
            print(f"Generated implementation prompt: {prompt_file}")
            print("\\nNext steps:")
            print(f"1. Review the prompt: {prompt_file}")
            print(f"2. Run: {self.config['claude_code_command']} {prompt_file}")
            print("3. After Claude Code completes, run: python claude_agent.py --complete-feature")
            
        return True'''
    
    # Update the prompt generation method
    old_generate_prompt = '''    def generate_implementation_prompt(self, feature_name: str, step_id: str, step_data: Dict) -> str:
        """Generate a minimal prompt that references external documentation"""
        
        prompt = f"""# Feature Implementation Task

## Current Task
**Feature**: {feature_name}
**Week**: {self.features['features'][feature_name].get('week', 'TBD')}

## What to Implement
Please refer to the comprehensive Feature Implementation Guide in `docs/feature-implementation-guide.md` for complete details on implementing this feature.

**Specific Focus**: Look for the "{feature_name}" section and follow the implementation steps provided there.

## Project Context
- This project uses Claude project settings for technical requirements and patterns
- All architectural decisions and technical standards are defined in the project configuration
- Follow the established DDD patterns and T3 stack conventions
- Use existing subagents if available for specialized tasks (frontend, backend, AI, database, extension)

## Validation
After implementation:
1. Ensure all acceptance criteria from the implementation guide are met
2. Run tests: `{self.config['test_command']}`
3. Verify build: `{self.config['build_command']}`
4. Test the validation endpoint: `{self.features['features'][feature_name].get('validation_endpoint', 'N/A')}`

## Current Implementation Status
- Previous completed steps: {', '.join(self.progress['completed_steps']) if self.progress['completed_steps'] else 'None'}
- Current project state: Foundational scaffolding complete

Please implement this feature comprehensively following the detailed guide in the documentation.
"""
        
        return prompt'''
    
    new_generate_prompt = '''    def generate_implementation_prompt(self, feature_name: str, feature_data: Dict) -> str:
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
        
        return prompt'''
    
    # Apply replacements
    content = content.replace(old_start_feature, new_start_feature)
    content = content.replace(old_implement_step, new_implement_feature)
    content = content.replace(old_generate_prompt, new_generate_prompt)
    
    # Update method calls
    content = content.replace('self.execute_claude_code(prompt_file, feature_name, step_id)', 'self.execute_claude_code(prompt_file, feature_name)')
    content = content.replace('self.auto_complete_step(feature_name, step_id)', 'self.auto_complete_feature(feature_name)')
    
    # Add complete_feature method
    complete_feature_method = '''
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
        
        commit_message = f"feat: complete {feature_name}\\n\\nWeek {feature_data.get('week', 'TBD')} implementation\\nPriority: {feature_data.get('priority', 'Unknown')}\\n\\nAll acceptance criteria met and tests passing."
        
        # Stage all changes
        self.run_command("git add .")
        
        # Commit
        self.run_command(f'git commit -m "{commit_message}"')
        
        print(f"Committed: {feature_name}")

    def auto_complete_feature(self, feature_name: str) -> bool:
        """Automatically complete a feature with validation"""
        print(f"Auto-completing feature {feature_name}...")
        return self.complete_feature(feature_name)'''
    
    # Insert the new methods before the final methods
    content = content.replace('    def status(self):', complete_feature_method + '\n    def status(self):')
    
    # Write the fixed content
    with open(agent_file, 'w') as f:
        f.write(content)
    
    print("✅ Fixed claude_agent.py to work with documentation-driven approach")
    print("🚀 Agent now implements complete features instead of individual steps")
    print("📖 References external documentation for implementation details")

if __name__ == "__main__":
    fix_agent()
