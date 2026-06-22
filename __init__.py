import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

try:
    from .server_routes import setup_routes
    setup_routes()
except Exception as e:
    print(f"[PromptForge] Server routes error: {e}")

WEB_DIRECTORY = "./web"
