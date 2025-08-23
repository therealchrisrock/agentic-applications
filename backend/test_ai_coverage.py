#!/usr/bin/env python3
"""
Standalone test runner for AI service coverage analysis.
This bypasses conftest.py issues to focus on AI service testing.
"""
import sys
import subprocess


def run_ai_tests():
    """Run AI service tests with coverage."""
    test_files = [
        "tests/unit/shared/test_ai_service.py",
        "tests/unit/domains/resume/test_resume_enhancement_service.py", 
        "tests/unit/api/test_ai_router.py"
    ]
    
    coverage_modules = [
        "src.shared.infrastructure.ai_service",
        "src.domains.resume.application.services.resume_enhancement_service",
        "src.api.v1.ai.ai_router"
    ]
    
    # Build coverage command
    cmd = [
        "uv", "run", "python", "-m", "pytest"
    ] + test_files + [
        "--no-cov-on-fail",
        "-v"
    ]
    
    # Add coverage for each module
    for module in coverage_modules:
        cmd.extend(["--cov", module])
    
    cmd.extend([
        "--cov-report=term-missing",
        "--cov-report=html:htmlcov",
        "--cov-fail-under=80"
    ])
    
    print("Running AI service tests with coverage analysis...")
    print("Command:", " ".join(cmd))
    print("-" * 80)
    
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"Error running tests: {e}")
        return 1


if __name__ == "__main__":
    exit_code = run_ai_tests()
    sys.exit(exit_code)