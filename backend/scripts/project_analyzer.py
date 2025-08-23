#!/usr/bin/env python3
"""
Enhanced project state detection for the Claude agent.
This analyzes the actual codebase to determine what's been implemented.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Set

class ProjectStateAnalyzer:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        
    def analyze_implementation_state(self) -> Dict:
        """Analyze the current state of implementation across the project"""
        
        state = {
            "database": self.analyze_database_state(),
            "backend": self.analyze_backend_state(), 
            "frontend": self.analyze_frontend_state(),
            "extension": self.analyze_extension_state(),
            "features": self.analyze_feature_completeness()
        }
        
        return state
    
    def analyze_database_state(self) -> Dict:
        """Check what database models and migrations exist"""
        prisma_schema = self.project_root / "apps/web-app/prisma/schema.prisma"
        migrations_dir = self.project_root / "apps/web-app/prisma/migrations"
        
        state = {
            "prisma_schema_exists": prisma_schema.exists(),
            "models": [],
            "migrations_count": 0
        }
        
        if prisma_schema.exists():
            content = prisma_schema.read_text()
            # Extract model names
            models = re.findall(r'model\s+(\w+)\s*{', content)
            state["models"] = models
            
        if migrations_dir.exists():
            migrations = list(migrations_dir.glob("*/migration.sql"))
            state["migrations_count"] = len(migrations)
            
        return state
    
    def analyze_backend_state(self) -> Dict:
        """Check FastAPI backend implementation"""
        backend_dir = self.project_root / "backend/src"
        
        state = {
            "domains": self.find_domains(backend_dir),
            "api_endpoints": self.find_api_endpoints(backend_dir),
            "repositories": self.find_repositories(backend_dir),
            "commands": self.find_commands(backend_dir)
        }
        
        return state
    
    def analyze_frontend_state(self) -> Dict:
        """Check Next.js frontend implementation"""
        web_dir = self.project_root / "apps/web-app/src"
        
        state = {
            "pages": self.find_pages(web_dir),
            "components": self.find_components(web_dir),
            "api_routes": self.find_api_routes(web_dir)
        }
        
        return state
    
    def analyze_extension_state(self) -> Dict:
        """Check browser extension implementation"""
        ext_dir = self.project_root / "apps/webext"
        
        state = {
            "entrypoints": self.find_extension_entrypoints(ext_dir),
            "content_scripts": self.find_content_scripts(ext_dir),
            "components": self.find_extension_components(ext_dir)
        }
        
        return state
    
    def analyze_feature_completeness(self) -> Dict:
        """Determine which features are likely complete based on codebase analysis"""
        
        # Define what indicates each feature is implemented
        feature_indicators = {
            "User Profile Management": {
                "database": ["UserProfile", "Education", "WorkExperience", "Skill", "Certification", "User", "Account"],
                "backend": ["profile_repository", "profile", "profiles.py", "user"],
                "frontend": ["profile/page", "profile/setup", "profile-form", "education", "work-experience"],
                "estimated_completeness": 0
            },
            "Resume Template System": {
                "database": ["ResumeTemplate"], 
                "backend": ["template_repository", "template", "templates.py"],
                "frontend": ["templates/page", "template-gallery", "template-preview"],
                "estimated_completeness": 0
            },
            "Basic Resume Generation": {
                "database": ["GeneratedResume"],
                "backend": ["resume_repository", "generate_resume", "resumes.py"],
                "frontend": ["builder/page", "resume-editor", "generation"],
                "estimated_completeness": 0
            },
            "Block-Based Resume Editor": {
                "database": [], # Uses existing GeneratedResume
                "backend": ["resume_blocks", "block_validation"],
                "frontend": ["lexical", "block-toolbar", "slash-menu"],
                "estimated_completeness": 0
            },
            "AI-Powered Personalization": {
                "database": [],
                "backend": ["langchain", "personalization", "ai.py"],
                "frontend": ["ai-suggestions", "job-description"],
                "estimated_completeness": 0
            },
            "PDF Export & Sharing": {
                "database": [],
                "backend": ["export", "pdf_generation"],
                "frontend": ["export", "pdf", "sharing"],
                "estimated_completeness": 0
            },
            "Extension Job Board Integration": {
                "database": [],
                "backend": [],
                "extension": ["linkedin.content", "job-extractor", "quick-apply"],
                "estimated_completeness": 0
            }
        }
        
        # Analyze each feature
        db_state = self.analyze_database_state()
        backend_state = self.analyze_backend_state()
        frontend_state = self.analyze_frontend_state()
        extension_state = self.analyze_extension_state()
        
        for feature_name, indicators in feature_indicators.items():
            completeness = 0
            total_indicators = 0
            
            # Check database indicators
            for model in indicators.get("database", []):
                total_indicators += 1
                if model in db_state["models"]:
                    completeness += 1
            
            # Check backend indicators  
            for indicator in indicators.get("backend", []):
                total_indicators += 1
                if self.check_backend_indicator(backend_state, indicator):
                    completeness += 1
            
            # Check frontend indicators
            for indicator in indicators.get("frontend", []):
                total_indicators += 1
                if self.check_frontend_indicator(frontend_state, indicator):
                    completeness += 1
                    
            # Check extension indicators
            for indicator in indicators.get("extension", []):
                total_indicators += 1
                if self.check_extension_indicator(extension_state, indicator):
                    completeness += 1
            
            if total_indicators > 0:
                indicators["estimated_completeness"] = completeness / total_indicators
            
        return feature_indicators
    
    def find_domains(self, backend_dir: Path) -> List[str]:
        """Find domain modules in backend"""
        domains_dir = backend_dir / "domains"
        if not domains_dir.exists():
            return []
        
        return [d.name for d in domains_dir.iterdir() if d.is_dir()]
    
    def find_api_endpoints(self, backend_dir: Path) -> List[str]:
        """Find API endpoint files"""
        api_dir = backend_dir / "api"
        if not api_dir.exists():
            return []
        
        endpoints = []
        for py_file in api_dir.rglob("*.py"):
            if py_file.name != "__init__.py":
                endpoints.append(py_file.stem)
        
        return endpoints
    
    def find_repositories(self, backend_dir: Path) -> List[str]:
        """Find repository files"""
        repos = []
        for repo_file in backend_dir.rglob("*repository*.py"):
            repos.append(repo_file.stem)
        return repos
    
    def find_commands(self, backend_dir: Path) -> List[str]:
        """Find command files"""
        commands = []
        for cmd_file in backend_dir.rglob("*command*.py"):
            commands.append(cmd_file.stem)
        return commands
    
    def find_pages(self, web_dir: Path) -> List[str]:
        """Find Next.js pages"""
        app_dir = web_dir / "app"
        if not app_dir.exists():
            return []
        
        pages = []
        for page_file in app_dir.rglob("page.tsx"):
            # Get relative path from app directory
            rel_path = page_file.parent.relative_to(app_dir)
            pages.append(str(rel_path))
        
        return pages
    
    def find_components(self, web_dir: Path) -> List[str]:
        """Find React components"""
        components_dir = web_dir / "components"
        if not components_dir.exists():
            return []
        
        components = []
        for comp_file in components_dir.rglob("*.tsx"):
            components.append(comp_file.stem)
        
        return components
    
    def find_api_routes(self, web_dir: Path) -> List[str]:
        """Find API routes"""
        api_dir = web_dir / "app/api"
        if not api_dir.exists():
            return []
        
        routes = []
        for route_file in api_dir.rglob("route.ts"):
            rel_path = route_file.parent.relative_to(api_dir)
            routes.append(str(rel_path))
        
        return routes
    
    def find_extension_entrypoints(self, ext_dir: Path) -> List[str]:
        """Find extension entrypoints"""
        entrypoints_dir = ext_dir / "entrypoints"
        if not entrypoints_dir.exists():
            return []
        
        entrypoints = []
        for entry_file in entrypoints_dir.rglob("*.ts"):
            entrypoints.append(entry_file.stem)
        
        return entrypoints
    
    def find_content_scripts(self, ext_dir: Path) -> List[str]:
        """Find content scripts"""
        scripts = []
        for script_file in ext_dir.rglob("*.content.ts"):
            scripts.append(script_file.stem)
        return scripts
    
    def find_extension_components(self, ext_dir: Path) -> List[str]:
        """Find extension components"""
        components_dir = ext_dir / "components"
        if not components_dir.exists():
            return []
        
        components = []
        for comp_file in components_dir.rglob("*.tsx"):
            components.append(comp_file.stem)
        
        return components
    
    def check_backend_indicator(self, backend_state: Dict, indicator: str) -> bool:
        """Check if a backend indicator exists"""
        return (indicator in backend_state["repositories"] or 
                indicator in backend_state["api_endpoints"] or
                indicator in backend_state["commands"] or
                any(indicator in domain for domain in backend_state["domains"]))
    
    def check_frontend_indicator(self, frontend_state: Dict, indicator: str) -> bool:
        """Check if a frontend indicator exists"""
        return (any(indicator in page for page in frontend_state["pages"]) or
                any(indicator in comp for comp in frontend_state["components"]) or
                any(indicator in route for route in frontend_state["api_routes"]))
    
    def check_extension_indicator(self, extension_state: Dict, indicator: str) -> bool:
        """Check if an extension indicator exists"""
        return (any(indicator in entry for entry in extension_state["entrypoints"]) or
                any(indicator in script for script in extension_state["content_scripts"]) or
                any(indicator in comp for comp in extension_state["components"]))

def analyze_project_state(project_root: str = None) -> Dict:
    """Main function to analyze project state"""
    if project_root is None:
        current_dir = Path.cwd()
        if current_dir.name == "scripts" and current_dir.parent.name == "backend":
            project_root = current_dir.parent.parent
        else:
            project_root = Path.cwd()
    
    analyzer = ProjectStateAnalyzer(Path(project_root))
    return analyzer.analyze_implementation_state()

if __name__ == "__main__":
    state = analyze_project_state()
    print(json.dumps(state, indent=2))
