"""
Core package management logic for TD-PackMan.
Handles TD Python detection, pip operations, and requirements.txt management.
"""

import subprocess
import sys
import os
import shutil
import platform
import json
from pathlib import Path
from typing import Optional


PACKAGES_DIR = "td_packages"
REQUIREMENTS_FILE = "requirements.txt"


def detect_td_python() -> Optional[str]:
    """Detect TouchDesigner's Python executable path."""
    system = platform.system()

    if system == "Darwin":
        candidates = [
            "/Applications/TouchDesigner.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3",
            "/Applications/TouchDesigner.app/Contents/Frameworks/Python.framework/Versions/3.11/bin/python3",
        ]
    elif system == "Windows":
        base = os.environ.get("PROGRAMFILES", "C:\\Program Files")
        candidates = [
            os.path.join(base, "Derivative", "TouchDesigner", "bin", "python.exe"),
            os.path.join(base, "Derivative", "TouchDesigner099", "bin", "python.exe"),
        ]
    else:
        candidates = []

    for path in candidates:
        if os.path.isfile(path):
            return path

    return None


def get_python_executable() -> str:
    """Get the Python executable to use for pip operations.

    Tries TD Python first, falls back to current interpreter.
    """
    td_python = detect_td_python()
    if td_python:
        return td_python
    return sys.executable


def get_packages_dir(project_dir: str) -> Path:
    """Get the td_packages directory for a project."""
    return Path(project_dir) / PACKAGES_DIR


def get_requirements_path(project_dir: str) -> Path:
    """Get the requirements.txt path for a project."""
    return Path(project_dir) / REQUIREMENTS_FILE


def init_project(project_dir: str) -> Path:
    """Initialize td_packages directory for a project."""
    packages_dir = get_packages_dir(project_dir)
    packages_dir.mkdir(parents=True, exist_ok=True)
    return packages_dir


def setup_sys_path(project_dir: str) -> None:
    """Add td_packages to sys.path if not already present."""
    packages_dir = str(get_packages_dir(project_dir))
    if packages_dir not in sys.path:
        sys.path.insert(0, packages_dir)


def install_package(project_dir: str, package_name: str) -> dict:
    """Install a package into the project's td_packages directory.

    Returns dict with 'success', 'message' keys.
    """
    packages_dir = init_project(project_dir)
    python = get_python_executable()

    try:
        result = subprocess.run(
            [python, "-m", "pip", "install",
             "--target", str(packages_dir),
             package_name],
            capture_output=True,
            text=True,
            timeout=120,
        )

        if result.returncode == 0:
            _update_requirements(project_dir)
            return {"success": True, "message": f"'{package_name}' 설치 완료"}
        else:
            return {"success": False, "message": result.stderr.strip()}

    except subprocess.TimeoutExpired:
        return {"success": False, "message": "설치 시간 초과 (120초)"}
    except FileNotFoundError:
        return {"success": False, "message": f"Python을 찾을 수 없음: {python}"}


def uninstall_package(project_dir: str, package_name: str) -> dict:
    """Remove a package from the project's td_packages directory.

    Returns dict with 'success', 'message' keys.
    """
    packages_dir = get_packages_dir(project_dir)
    removed = False

    for item in packages_dir.iterdir():
        name_lower = item.name.lower().replace("-", "_")
        pkg_lower = package_name.lower().replace("-", "_")

        if name_lower == pkg_lower or name_lower.startswith(pkg_lower + "-"):
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
            removed = True

    # Also remove .dist-info directories
    for item in packages_dir.iterdir():
        if item.is_dir() and item.name.endswith(".dist-info"):
            dist_name = item.name.split("-")[0].lower().replace("-", "_")
            if dist_name == package_name.lower().replace("-", "_"):
                shutil.rmtree(item)
                removed = True

    if removed:
        _update_requirements(project_dir)
        return {"success": True, "message": f"'{package_name}' 삭제 완료"}
    else:
        return {"success": False, "message": f"'{package_name}'를 찾을 수 없음"}


def list_packages(project_dir: str) -> list[dict]:
    """List installed packages in td_packages.

    Returns list of dicts with 'name', 'version' keys.
    """
    packages_dir = get_packages_dir(project_dir)
    packages = []

    if not packages_dir.exists():
        return packages

    for item in packages_dir.iterdir():
        if item.is_dir() and item.name.endswith(".dist-info"):
            meta_file = item / "METADATA"
            if not meta_file.exists():
                meta_file = item / "PKG-INFO"

            name = item.name.rsplit("-", 1)[0] if "-" in item.name else item.name
            version = "unknown"

            if meta_file.exists():
                for line in meta_file.read_text(errors="ignore").splitlines():
                    if line.startswith("Name:"):
                        name = line.split(":", 1)[1].strip()
                    elif line.startswith("Version:"):
                        version = line.split(":", 1)[1].strip()
                        break

            packages.append({"name": name, "version": version})

    packages.sort(key=lambda p: p["name"].lower())
    return packages


def install_from_requirements(project_dir: str) -> dict:
    """Install all packages from requirements.txt.

    Returns dict with 'success', 'message', 'count' keys.
    """
    req_path = get_requirements_path(project_dir)

    if not req_path.exists():
        return {"success": False, "message": "requirements.txt가 없습니다", "count": 0}

    packages_dir = init_project(project_dir)
    python = get_python_executable()

    try:
        result = subprocess.run(
            [python, "-m", "pip", "install",
             "--target", str(packages_dir),
             "-r", str(req_path)],
            capture_output=True,
            text=True,
            timeout=300,
        )

        if result.returncode == 0:
            count = len([
                line for line in req_path.read_text().splitlines()
                if line.strip() and not line.startswith("#")
            ])
            return {"success": True, "message": "전체 설치 완료", "count": count}
        else:
            return {"success": False, "message": result.stderr.strip(), "count": 0}

    except subprocess.TimeoutExpired:
        return {"success": False, "message": "설치 시간 초과 (300초)", "count": 0}


def _update_requirements(project_dir: str) -> None:
    """Update requirements.txt from currently installed packages."""
    packages = list_packages(project_dir)
    req_path = get_requirements_path(project_dir)

    lines = []
    for pkg in packages:
        if pkg["version"] != "unknown":
            lines.append(f"{pkg['name']}=={pkg['version']}")
        else:
            lines.append(pkg["name"])

    req_path.write_text("\n".join(sorted(lines)) + "\n" if lines else "")


def get_env_info(project_dir: str) -> dict:
    """Get environment information."""
    td_python = detect_td_python()
    packages_dir = get_packages_dir(project_dir)

    info = {
        "td_python": td_python or "감지 안 됨",
        "current_python": sys.executable,
        "python_version": sys.version.split()[0],
        "platform": platform.system(),
        "project_dir": project_dir,
        "packages_dir": str(packages_dir),
        "packages_exists": packages_dir.exists(),
        "package_count": len(list_packages(project_dir)),
    }
    return info
