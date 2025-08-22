#!/usr/bin/env python3
"""
Integration script to add intelligent project state detection to claude_agent.py
"""

from pathlib import Path

def add_project_analysis():
    """Add project state analysis to the claude agent"""
    
    script_dir = Path(__file__).parent
    agent_file = script_dir / "claude_agent.py"
    
    # Read current content
    with open(agent_file, 'r') as f:
        content = f.read()
    
    # Add import for project analyzer
    import_addition = """import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import argparse
import yaml
from project_analyzer import analyze_project_state"""
    
    content = content.replace(
        """import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import argparse
import yaml""",
        import_addition
    )
    
    # Add project state analysis to __init__
    init_addition = """        
        # Analyze current project state
        self.project_state = self.analyze_current_state()
        if self.project_state:
            print(f"🔍 Project analysis complete:")
            features_state = self.project_state.get('features', {})
            for feature_name, state in features_state.items():
                completeness = state.get('estimated_completeness', 0)
                status = "🟢 Complete" if completeness > 0.8 else "🟡 Partial" if completeness > 0.3 else "🔴 Not Started"
                print(f"   {status} {feature_name} ({completeness:.0%})")"""
    
    content = content.replace(
        'print(f"🐍 Script directory: {self.script_dir}")',
        'print(f"🐍 Script directory: {self.script_dir}")' + init_addition
    )
    
    # Add analysis method
    analysis_method = '''
    def analyze_current_state(self) -> Dict:
        """Analyze the current implementation state of the project"""
        try:
            return analyze_project_state(str(self.project_root))
        except Exception as e:
            print(f"⚠️  Could not analyze project state: {e}")
            return {}
    
    def get_feature_completeness(self, feature_name: str) -> float:
        """Get the estimated completeness of a feature (0.0 to 1.0)"""
        if not self.project_state:
            return 0.0
        
        features = self.project_state.get('features', {})
        feature_data = features.get(feature_name, {})
        return feature_data.get('estimated_completeness', 0.0)
    
    def should_skip_feature(self, feature_name: str) -> bool:
        """Determine if a feature should be skipped because it's already implemented"""
        completeness = self.get_feature_completeness(feature_name)
        threshold = self.config.get('skip_threshold', 0.8)  # Skip if 80%+ complete
        
        if completeness >= threshold:
            print(f"⏭️  Skipping {feature_name} - already {completeness:.0%} complete")
            return True
        
        return False
    
    def get_implementation_context(self, feature_name: str) -> str:
        """Get context about what's already implemented for this feature"""
        if not self.project_state:
            return "No project analysis available."
        
        completeness = self.get_feature_completeness(feature_name)
        features = self.project_state.get('features', {})
        feature_data = features.get(feature_name, {})
        
        context = f"## Current Implementation Status for {feature_name}\\n"
        context += f"**Estimated Completeness**: {completeness:.0%}\\n\\n"
        
        if completeness > 0:
            context += "### What's Already Implemented:\\n"
            
            # Check database
            db_indicators = feature_data.get('database', [])
            db_state = self.project_state.get('database', {})
            existing_models = db_state.get('models', [])
            
            for model in db_indicators:
                status = "✅" if model in existing_models else "❌"
                context += f"- {status} Database Model: {model}\\n"
            
            # Check backend  
            backend_indicators = feature_data.get('backend', [])
            backend_state = self.project_state.get('backend', {})
            
            for indicator in backend_indicators:
                exists = self.check_backend_exists(backend_state, indicator)
                status = "✅" if exists else "❌"
                context += f"- {status} Backend: {indicator}\\n"
            
            # Check frontend
            frontend_indicators = feature_data.get('frontend', [])
            frontend_state = self.project_state.get('frontend', {})
            
            for indicator in frontend_indicators:
                exists = self.check_frontend_exists(frontend_state, indicator)
                status = "✅" if exists else "❌"
                context += f"- {status} Frontend: {indicator}\\n"
        
        if completeness < 1.0:
            context += f"\\n### Still Need to Implement:\\n"
            context += f"Focus on completing the remaining {(1-completeness):.0%} of this feature.\\n"
        
        return context
    
    def check_backend_exists(self, backend_state: Dict, indicator: str) -> bool:
        """Check if backend component exists"""
        return (indicator in backend_state.get("repositories", []) or 
                indicator in backend_state.get("api_endpoints", []) or
                indicator in backend_state.get("commands", []))
    
    def check_frontend_exists(self, frontend_state: Dict, indicator: str) -> bool:
        """Check if frontend component exists"""
        pages = frontend_state.get("pages", [])
        components = frontend_state.get("components", [])
        routes = frontend_state.get("api_routes", [])
        
        return (any(indicator in page for page in pages) or
                any(indicator in comp for comp in components) or
                any(indicator in route for route in routes))'''
    
    # Insert the analysis methods before the status method
    content = content.replace('    def status(self):', analysis_method + '\n    def status(self):')
    
    # Update the start_feature method to check completeness
    old_start = '''        if feature_name not in self.features.get('features', {}):
            print(f"Error: Feature '{feature_name}' not found")
            return False'''
    
    new_start = '''        if feature_name not in self.features.get('features', {}):
            print(f"Error: Feature '{feature_name}' not found")
            return False
        
        # Check if feature is already implemented
        if self.should_skip_feature(feature_name) and not self.config.get('force_implementation', False):
            # Mark as completed and move to next
            if 'completed_features' not in self.progress:
                self.progress['completed_features'] = []
            if feature_name not in self.progress['completed_features']:
                self.progress['completed_features'].append(feature_name)
                self.save_progress()
            
            # Auto-continue to next feature if enabled
            if self.config.get('auto_continue_features', False):
                next_feature = self.get_next_feature(feature_name)
                if next_feature:
                    return self.start_feature(next_feature)
            return True'''
    
    content = content.replace(old_start, new_start)
    
    # Update the prompt generation to include implementation context
    old_prompt = '''        prompt = f"""# Feature Implementation Task

## Current Task
**Feature**: {feature_name}
**Week**: {feature_data.get('week', 'TBD')}
**Priority**: {feature_data.get('priority', 'Unknown')}
**Estimated Hours**: {feature_data.get('estimated_hours', 'Unknown')}

## What to Implement'''
    
    new_prompt = '''        implementation_context = self.get_implementation_context(feature_name)
        
        prompt = f"""# Feature Implementation Task

## Current Task
**Feature**: {feature_name}
**Week**: {feature_data.get('week', 'TBD')}
**Priority**: {feature_data.get('priority', 'Unknown')}
**Estimated Hours**: {feature_data.get('estimated_hours', 'Unknown')}

{implementation_context}

## What to Implement'''
    
    content = content.replace(old_prompt, new_prompt)
    
    # Write updated content
    with open(agent_file, 'w') as f:
        f.write(content)
    
    print("✅ Enhanced claude_agent.py with intelligent project analysis")
    print("🧠 Agent now detects what's already implemented")
    print("⏭️  Will skip features that are already complete")
    print("📊 Shows implementation progress for each feature")

if __name__ == "__main__":
    add_project_analysis()
