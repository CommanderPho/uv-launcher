"""Generate platform-specific launcher scripts."""
import os
import platform
import stat
from enum import Enum
from pathlib import Path
from typing import Dict


class Platform(Enum):
    """Platform types for launcher generation."""
    WINDOWS = "windows"
    UNIX = "unix"


def detect_platform() -> Platform:
    """Detect the current platform.
    
    Returns:
        Platform enum value (WINDOWS or UNIX)
    """
    system = platform.system().lower()
    if system == "windows":
        return Platform.WINDOWS
    return Platform.UNIX


def generate_sh_script(name: str, entry_point: str, project_path: Path) -> str:
    """Generate a Unix/macOS shell script launcher.
    
    Args:
        name: Script name
        entry_point: Entry point (e.g., "module:function")
        project_path: Path to the project root
        
    Returns:
        Shell script content as string
    """
    return f"""#!/bin/sh
cd "$(dirname "$0")/.." || exit
uv run {entry_point} "$@"
"""


def generate_bat_script(name: str, entry_point: str, project_path: Path) -> str:
    """Generate a Windows batch script launcher.
    
    Args:
        name: Script name
        entry_point: Entry point (e.g., "module:function")
        project_path: Path to the project root
        
    Returns:
        Batch script content as string
    """
    return f"""@echo off
cd /d "%~dp0.."
uv run {entry_point} %*
"""


def generate_ps1_script(name: str, entry_point: str, project_path: Path) -> str:
    """Generate a Windows PowerShell script launcher.
    
    Args:
        name: Script name
        entry_point: Entry point (e.g., "module:function")
        project_path: Path to the project root
        
    Returns:
        PowerShell script content as string
    """
    return f"""$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $scriptDir "..")
uv run {entry_point} $args
"""


def generate_launchers(scripts: Dict[str, str], project_path: Path, output_dir: Path) -> None:
    """Generate platform-specific launcher scripts.
    
    Args:
        scripts: Dictionary mapping script names to entry points
        project_path: Path to the project root
        output_dir: Directory where launcher scripts will be written
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    current_platform = detect_platform()
    
    for script_name, entry_point in scripts.items():
        if current_platform == Platform.WINDOWS:
            # Generate .bat file
            bat_path = output_dir / f"{script_name}.bat"
            bat_content = generate_bat_script(script_name, entry_point, project_path)
            bat_path.write_text(bat_content, encoding="utf-8")
            
            # Generate .ps1 file
            ps1_path = output_dir / f"{script_name}.ps1"
            ps1_content = generate_ps1_script(script_name, entry_point, project_path)
            ps1_path.write_text(ps1_content, encoding="utf-8")
        else:
            # Generate .sh file
            sh_path = output_dir / f"{script_name}.sh"
            sh_content = generate_sh_script(script_name, entry_point, project_path)
            sh_path.write_text(sh_content, encoding="utf-8")
            
            # Make executable
            current_mode = sh_path.stat().st_mode
            sh_path.chmod(current_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
