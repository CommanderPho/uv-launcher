---
name: UV Launcher Tool Implementation
overview: Implement a complete UV tool that discovers scripts from pyproject.toml, generates platform-specific launcher scripts, and provides a list command. The tool will use `uv run` internally and support nested script paths.
todos:
  - id: update-dependencies
    content: Update pyproject.toml with required dependencies (tomli for TOML parsing, handle Python version compatibility)
    status: completed
  - id: implement-discover
    content: Implement discover.py with functions to parse pyproject.toml and extract project.scripts section, supporting nested paths
    status: completed
  - id: implement-generator
    content: Implement generator.py with platform detection and launcher script generation (.sh, .bat, .ps1 templates)
    status: completed
  - id: implement-cli
    content: Implement cli.py with argparse for generate and list commands, including path argument support
    status: completed
  - id: update-main
    content: Update __init__.py main() function to integrate CLI parser
    status: completed
  - id: update-readme
    content: Update README.md with usage instructions and examples
    status: completed
---

# UV Launcher Tool Implementation

## Overview

Build a reusable UV tool that auto-discovers scripts from `[project.scripts]` in pyproject.toml and generates platform-specific launcher scripts (.sh for Unix/macOS, .bat/.ps1 for Windows) that use `uv run` internally.

## Architecture

```mermaid
flowchart TD
    CLI[CLI Entry Point] --> Discover[Discover Module]
    CLI --> Generate[Generator Module]
    CLI --> List[List Command]
    
    Discover --> ParseTOML[Parse pyproject.toml]
    ParseTOML --> ExtractScripts[Extract project.scripts]
    
    Generate --> DetectPlatform[Detect Platform]
    DetectPlatform --> Unix[Generate .sh scripts]
    DetectPlatform --> Windows[Generate .bat/.ps1 scripts]
    
    Unix --> WriteFiles[Write to scripts/ directory]
    Windows --> WriteFiles
    
    List --> FormatOutput[Format script list with descriptions]
```

## Implementation Details

### 1. CLI Module (`src/uv_launcher/cli.py`)

- Use `argparse` for command-line interface
- Commands:
  - `generate [--path PATH]` - Generate launcher scripts (default: current directory)
  - `list [--path PATH]` - List all discovered scripts (default: current directory)
- Handle errors gracefully with clear messages

### 2. Discovery Module (`src/uv_launcher/discover.py`)

- `discover_scripts(project_path: Path) -> Dict[str, str]`
  - Read and parse `pyproject.toml` using `tomli` or `tomllib` (Python 3.11+)
  - Extract `[project.scripts]` section
  - Support nested paths (e.g., `scripts.run:main`)
  - Return dict mapping script names to entry points
- `get_project_root(path: Path) -> Path`
  - Find pyproject.toml by walking up directory tree
  - Handle path resolution

### 3. Generator Module (`src/uv_launcher/generator.py`)

- `detect_platform() -> Platform`
  - Detect OS (Windows vs Unix/macOS)
  - Return enum or string identifier
- `generate_launchers(scripts: Dict[str, str], project_path: Path, output_dir: Path) -> None`
  - Create `scripts/` directory if it doesn't exist
  - Generate appropriate launcher files based on platform:
    - Unix/macOS: `.sh` files with shebang and `uv run` command
    - Windows: `.bat` and `.ps1` files with `uv run` command
  - Make Unix scripts executable (chmod +x)
  - Overwrite existing scripts automatically
- Template functions:
  - `generate_sh_script(name: str, entry_point: str, project_path: Path) -> str`
  - `generate_bat_script(name: str, entry_point: str, project_path: Path) -> str`
  - `generate_ps1_script(name: str, entry_point: str, project_path: Path) -> str`

### 4. Main Entry Point (`src/uv_launcher/__init__.py`)

- Update `main()` to call CLI parser
- Handle top-level exceptions

### 5. Dependencies (`pyproject.toml`)

- Add `tomli` for TOML parsing (Python < 3.11) or use `tomllib` (Python 3.11+)
- Consider `typing-extensions` for better type hints if needed

## File Structure

- `src/uv_launcher/cli.py` - Command-line interface with argparse
- `src/uv_launcher/discover.py` - Script discovery from pyproject.toml
- `src/uv_launcher/generator.py` - Platform-specific launcher generation
- `src/uv_launcher/__init__.py` - Main entry point

## Launcher Script Templates

### Unix/macOS (.sh)

```bash
#!/bin/sh
cd "$(dirname "$0")/.." || exit
uv run <entry_point>
```

### Windows (.bat)

```batch
@echo off
cd /d "%~dp0.."
uv run <entry_point>
```

### Windows (.ps1)

```powershell
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $scriptDir "..")
uv run <entry_point>
```

## Error Handling

- Handle missing pyproject.toml gracefully
- Handle missing `[project.scripts]` section
- Handle invalid entry point formats
- Provide clear error messages for all failure cases

## Testing Considerations

- Test with various pyproject.toml configurations
- Test platform detection
- Test nested script paths
- Test overwrite behavior
- Test path resolution (relative and absolute)