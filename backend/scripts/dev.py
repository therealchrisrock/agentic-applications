#!/usr/bin/env python3
"""Development scripts for the agentic resume backend."""

import subprocess
import sys
from pathlib import Path


def run_command(command: list[str]) -> int:
    """Run a command and return its exit code."""
    print(f"Running: {' '.join(command)}")
    return subprocess.run(command).returncode


def test() -> int:
    """Run tests."""
    return run_command(["uv", "run", "pytest"])


def test_unit() -> int:
    """Run unit tests only."""
    return run_command(["uv", "run", "pytest", "-m", "unit", "tests/unit/"])


def test_integration() -> int:
    """Run integration tests only."""
    return run_command(["uv", "run", "pytest", "-m", "integration", "tests/integration/"])


def test_coverage() -> int:
    """Run tests with coverage."""
    return run_command([
        "uv", "run", "pytest",
        "--cov=src", "--cov-report=html", "--cov-report=term-missing"
    ])


def test_watch() -> int:
    """Run tests in watch mode."""
    return run_command(["uv", "run", "pytest-watch", "--", "tests/"])


def lint() -> int:
    """Run linting."""
    exit_code = 0
    exit_code |= run_command(["uv", "run", "flake8", "src", "tests"])
    exit_code |= run_command(["uv", "run", "mypy", "src"])
    return exit_code


def format_code() -> int:
    """Format code."""
    exit_code = 0
    exit_code |= run_command(["uv", "run", "black", "src", "tests"])
    exit_code |= run_command(["uv", "run", "isort", "src", "tests"])
    return exit_code


def format_check() -> int:
    """Check code formatting."""
    exit_code = 0
    exit_code |= run_command(["uv", "run", "black", "--check", "src", "tests"])
    exit_code |= run_command(["uv", "run", "isort", "--check-only", "src", "tests"])
    return exit_code


def dev() -> int:
    """Start development server."""
    return run_command([
        "uv", "run", "uvicorn", "src.api.main:app", 
        "--reload", "--port", "8000", "--host", "0.0.0.0"
    ])


def install() -> int:
    """Install dependencies."""
    return run_command(["uv", "sync"])


def install_dev() -> int:
    """Install with dev dependencies."""
    return run_command(["uv", "sync", "--group", "dev"])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        available_commands = [
            "test", "test-unit", "test-integration", "test-coverage", "test-watch",
            "lint", "format", "format-check", "dev", "install", "install-dev"
        ]
        print(f"Available commands: {', '.join(available_commands)}")
        sys.exit(1)
    
    command = sys.argv[1].replace("-", "_")
    if command in globals() and callable(globals()[command]):
        sys.exit(globals()[command]())
    else:
        print(f"Unknown command: {sys.argv[1]}")
        print("Use 'python scripts/dev.py' to see available commands")
        sys.exit(1)