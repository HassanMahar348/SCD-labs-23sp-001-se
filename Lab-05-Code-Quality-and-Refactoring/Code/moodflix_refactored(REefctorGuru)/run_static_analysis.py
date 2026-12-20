"""Run flake8, pylint, mypy and bandit and save one report file each.

Usage:  python run_static_analysis.py [folder_with_code] [report_folder]
Install the tools first:  pip install flake8 pylint mypy bandit
"""
# Only the fixed commands below are ever run, so the import is safe.
import subprocess  # nosec B404
import sys
from pathlib import Path

COMMANDS = {
    "flake8": ["flake8", "."],
    "pylint": ["pylint", "--recursive=y", "."],
    "mypy": ["mypy", "--ignore-missing-imports", "--check-untyped-defs", "."],
    "bandit": ["bandit", "-r", "."],
}


def main():
    """Run every tool inside the code folder and write reports/<tool>.txt."""
    code = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    reports = Path(sys.argv[2] if len(sys.argv) > 2 else "reports").resolve()
    reports.mkdir(exist_ok=True)
    for tool, command in COMMANDS.items():
        # Fixed argument list, no shell: nothing user-supplied is executed.
        result = subprocess.run(  # nosec B603
            [sys.executable, "-m", *command], cwd=code, check=False,
            capture_output=True, text=True,
        )
        text = result.stdout + result.stderr
        (reports / f"{tool}.txt").write_text(text or "(no output)\n",
                                             encoding="utf-8")
        print(f"{tool:7} -> {reports / (tool + '.txt')}")


if __name__ == "__main__":
    main()
