"""UV Launcher - Auto-discover and generate platform-specific launcher scripts."""
from uv_launcher.cli import main as cli_main


def main() -> None:
    """Main entry point for uv-launcher."""
    import sys
    sys.exit(cli_main())
