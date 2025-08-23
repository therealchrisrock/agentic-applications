#!/usr/bin/env python3
"""
Quick test to see current detection before fixing
"""

import sys
from pathlib import Path

# Add current directory to path
script_dir = Path(__file__).parent
sys.path.append(str(script_dir))

from project_analyzer import analyze_project_state

print("🔍 Current project analysis...")
state = analyze_project_state()

print(f"\nDatabase models: {state.get('database', {}).get('models', [])}")
print(f"Database exists: {state.get('database', {}).get('prisma_schema_exists', False)}")

features = state.get('features', {})
for feature_name, feature_data in features.items():
    completeness = feature_data.get('estimated_completeness', 0)
    print(f"{feature_name}: {completeness:.0%}")
