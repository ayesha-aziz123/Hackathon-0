#!/usr/bin/env python3
"""
Run the orchestrator for Silver Tier AI Employee
"""
import sys
import os
from pathlib import Path

# Add the project root to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from orchestrator.orchestrator import Orchestrator


def main():
    """Main entry point for the orchestrator."""
    # Get vault path from command line argument or environment variable
    if len(sys.argv) > 1:
        vault_path = Path(sys.argv[1])
    elif os.getenv('VAULT_PATH'):
        vault_path = Path(os.getenv('VAULT_PATH'))
    else:
        print("Error: Please provide vault path as command line argument or set VAULT_PATH environment variable")
        print("Usage: python run_orchestrator.py <vault_path>")
        sys.exit(1)

    print(f"Starting orchestrator for vault: {vault_path}")

    # Create and start the orchestrator
    orchestrator = Orchestrator(vault_path)

    try:
        orchestrator.start_monitoring()
    except KeyboardInterrupt:
        print("\nShutting down orchestrator...")
        orchestrator.stop()


if __name__ == "__main__":
    main()