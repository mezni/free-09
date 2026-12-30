import os
import sys

# Add the control-plane source to the Python path so agent_platform can be imported
_src_path = os.path.join(os.path.dirname(__file__), "..", "apps", "control-plane", "src")
if os.path.isdir(_src_path) and _src_path not in sys.path:
    sys.path.insert(0, _src_path)
