#!/usr/bin/env python3
"""
Fix the project analyzer to work with your actual project structure
"""

from pathlib import Path

def fix_project_analyzer():
    """Update the project analyzer to use correct paths"""
    
    script_dir = Path(__file__).parent
    analyzer_file = script_dir / "project_analyzer.py"
    
    # Read current content
    with open(analyzer_file, 'r') as f:
        content = f.read()
    
    # Fix the paths to match your actual structure
    path_fixes = [
        # Fix web app path
        ('self.project_root / "apps/web/prisma/schema.prisma"', 
         'self.project_root / "apps/web-app/prisma/schema.prisma"'),
        
        ('self.project_root / "apps/web/prisma/migrations"', 
         'self.project_root / "apps/web-app/prisma/migrations"'),
        
        ('self.project_root / "apps/web/src"', 
         'self.project_root / "apps/web-app/src"'),
        
        # Fix extension path 
        ('self.project_root / "apps/extension"',
         'self.project_root / "apps/webext"')
    ]
    
    for old_path, new_path in path_fixes:
        content = content.replace(old_path, new_path)
    
    # Also update the feature indicators to be more comprehensive
    old_indicators = '''feature_indicators = {
            "User Profile Management": {
                "database": ["UserProfile"],
                "backend": ["profile_repository", "profile", "profiles.py"],
                "frontend": ["profile/page", "profile/setup", "profile-form"],
                "estimated_completeness": 0
            },'''
    
    new_indicators = '''feature_indicators = {
            "User Profile Management": {
                "database": ["UserProfile", "Education", "WorkExperience", "Skill", "Certification", "User", "Account"],
                "backend": ["profile_repository", "profile", "profiles.py", "user"],
                "frontend": ["profile/page", "profile/setup", "profile-form", "education", "work-experience"],
                "estimated_completeness": 0
            },'''
    
    content = content.replace(old_indicators, new_indicators)
    
    # Write updated content
    with open(analyzer_file, 'w') as f:
        f.write(content)
    
    print("✅ Fixed project analyzer to use correct paths:")
    print("   📁 apps/web-app/ (instead of apps/web/)")
    print("   📁 apps/webext/ (instead of apps/extension/)")
    print("   🗃️  Enhanced User Profile feature detection")

def test_analyzer():
    """Test the fixed analyzer"""
    script_dir = Path(__file__).parent
    
    # Import and test
    import sys
    sys.path.append(str(script_dir))
    
    from project_analyzer import analyze_project_state
    
    print("\n🧪 Testing project analysis...")
    state = analyze_project_state()
    
    print(f"\n📊 Analysis Results:")
    print(f"Database models found: {state.get('database', {}).get('models', [])}")
    
    features = state.get('features', {})
    user_profile = features.get('User Profile Management', {})
    completeness = user_profile.get('estimated_completeness', 0)
    
    print(f"User Profile Management completeness: {completeness:.0%}")
    
    if completeness > 0:
        print("✅ Analyzer now correctly detects your existing implementation!")
    else:
        print("❌ Still not detecting properly - need further debugging")

if __name__ == "__main__":
    fix_project_analyzer()
    test_analyzer()
