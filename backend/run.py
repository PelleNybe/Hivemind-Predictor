"""
HiveMind Predictor Backend Startup Entry
"""

import os
import sys

# Fix Windows console Western garbled characters problem: set UTF-8 encoding before all imports
if sys.platform == "win32":
    # Set environment variable to ensure Python uses UTF-8
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    # Reconfigure standard output stream to UTF-8
    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Add project root directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.config import Config


# Create app (exposed for Vercel)
app = create_app()


def main():
    """Main function"""
    # Validate configuration
    errors = Config.validate()
    if errors:
        print("Configuration error:")
        for err in errors:
            print(f"  - {err}")
        print("\nPlease check the configuration in the .env file")
        sys.exit(1)

    # Get run configuration
    host = os.environ.get("FLASK_HOST", "0.0.0.0")
    port = int(os.environ.get("FLASK_PORT", 5001))
    debug = Config.DEBUG

    # Start service
    from app.utils.socket_events import socketio

    socketio.run(app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)


if __name__ == "__main__":
    main()
