"""
TouchDesigner initialization script.

Place this in a Text DAT and call it from an Execute DAT's onStart callback,
or paste it into a CHOP Execute's onStart.

This script:
1. Adds td_packages/ to sys.path so installed packages are importable
2. Provides a launch_packman() function to open the UI
"""

import sys
import os
import subprocess
import threading


def _get_project_dir():
    """Get the directory where the current .toe file lives."""
    return project.folder


def _init_packages():
    """Add td_packages to sys.path."""
    project_dir = _get_project_dir()
    packages_dir = os.path.join(project_dir, "td_packages")

    if not os.path.exists(packages_dir):
        os.makedirs(packages_dir)

    if packages_dir not in sys.path:
        sys.path.insert(0, packages_dir)
        print(f"[TD-PackMan] td_packages added to sys.path: {packages_dir}")

    print(f"[TD-PackMan] Project: {project_dir}")
    print(f"[TD-PackMan] Python: {sys.version}")


def launch_packman():
    """Launch the TD-PackMan UI in a separate thread."""
    project_dir = _get_project_dir()

    # Find the tdpm package - look in project directory first
    tdpm_path = os.path.join(project_dir, "TD-PackMan")
    if not os.path.exists(tdpm_path):
        # Try parent directory
        tdpm_path = os.path.join(os.path.dirname(project_dir), "TD-PackMan")

    def _run():
        subprocess.Popen(
            [sys.executable, "-m", "tdpm", project_dir],
            cwd=tdpm_path,
        )

    threading.Thread(target=_run, daemon=True).start()
    print("[TD-PackMan] UI launched")


# Auto-initialize on load
_init_packages()
