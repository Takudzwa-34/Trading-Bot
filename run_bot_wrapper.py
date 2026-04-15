# run_bot_wrapper.py
# Wrapper script to run main.py and capture output

import subprocess
import sys
import os


def run_bot():
    """Run main.py and return output"""
    result = subprocess.run(
        [sys.executable, "main.py"],
        capture_output=True,
        text=True,
        cwd=os.path.dirname(os.path.abspath(__file__))
    )

    print(result.stdout)
    if result.stderr:
        print("Errors:", result.stderr, file=sys.stderr)

    return result.returncode


if __name__ == "__main__":
    exit_code = run_bot()
    sys.exit(exit_code)