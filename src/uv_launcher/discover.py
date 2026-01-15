"""Discover scripts from pyproject.toml."""
import sys
from pathlib import Path
from typing import Dict

try:
    import tomllib
except ImportError:
    import tomli as tomllib


def get_project_root(path: Path) -> Path:
    """Find the project root by locating pyproject.toml.
    
    Args:
        path: Starting path to search from (can be file or directory)
        
    Returns:
        Path to the directory containing pyproject.toml
        
    Raises:
        FileNotFoundError: If pyproject.toml is not found
    """
    current = path.resolve()
    
    # If path is a file, start from its parent
    if current.is_file():
        current = current.parent
    
    # Walk up the directory tree
    while current != current.parent:
        pyproject_path = current / "pyproject.toml"
        if pyproject_path.exists():
            return current
        current = current.parent
    
    raise FileNotFoundError(f"pyproject.toml not found starting from {path}")


def discover_scripts(project_path: Path) -> Dict[str, str]:
    """Discover scripts from pyproject.toml.
    
    Args:
        project_path: Path to the project directory (containing pyproject.toml)
        
    Returns:
        Dictionary mapping script names to entry points
        
    Raises:
        FileNotFoundError: If pyproject.toml is not found
        KeyError: If [project.scripts] section is missing
    """
    project_root = get_project_root(project_path)
    pyproject_path = project_root / "pyproject.toml"
    
    if not pyproject_path.exists():
        raise FileNotFoundError(f"pyproject.toml not found at {pyproject_path}")
    
    with open(pyproject_path, "rb") as f:
        data = tomllib.load(f)
    
    project_data = data.get("project", {})
    scripts = project_data.get("scripts", {})
    
    if not scripts:
        raise KeyError(f"No [project.scripts] section found in {pyproject_path}")
    
    return dict(scripts)
