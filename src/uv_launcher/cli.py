"""Command-line interface for uv-launcher."""
import argparse
import sys
from pathlib import Path

from uv_launcher import discover, generator


def cmd_generate(args: argparse.Namespace) -> int:
    """Generate launcher scripts.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    try:
        project_path = Path(args.path).resolve() if args.path else Path.cwd()
        scripts = discover.discover_scripts(project_path)
        
        if not scripts:
            print("No scripts found in pyproject.toml", file=sys.stderr)
            return 1
        
        output_dir = project_path / "scripts"
        generator.generate_launchers(scripts, project_path, output_dir)
        
        platform_name = generator.detect_platform().value
        script_count = len(scripts)
        print(f"Generated {script_count} launcher script(s) in {output_dir} for {platform_name}")
        return 0
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


def cmd_list(args: argparse.Namespace) -> int:
    """List discovered scripts.
    
    Args:
        args: Parsed command-line arguments
        
    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    try:
        project_path = Path(args.path).resolve() if args.path else Path.cwd()
        scripts = discover.discover_scripts(project_path)
        
        if not scripts:
            print("No scripts found in pyproject.toml")
            return 0
        
        print(f"Found {len(scripts)} script(s) in {project_path / 'pyproject.toml'}:")
        print()
        for name, entry_point in sorted(scripts.items()):
            print(f"  {name}")
            print(f"    Entry point: {entry_point}")
            print()
        return 0
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except KeyError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        return 1


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser.
    
    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="Auto-discover scripts from pyproject.toml and generate platform-specific launcher scripts",
        prog="uv-launcher"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Generate command
    generate_parser = subparsers.add_parser("generate", help="Generate launcher scripts")
    generate_parser.add_argument(
        "--path",
        type=str,
        default=None,
        help="Path to project directory (default: current directory)"
    )
    generate_parser.set_defaults(func=cmd_generate)
    
    # List command
    list_parser = subparsers.add_parser("list", help="List discovered scripts")
    list_parser.add_argument(
        "--path",
        type=str,
        default=None,
        help="Path to project directory (default: current directory)"
    )
    list_parser.set_defaults(func=cmd_list)
    
    return parser


def main() -> int:
    """Main CLI entry point.
    
    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    return args.func(args)
