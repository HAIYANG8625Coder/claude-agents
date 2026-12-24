"""PreToolUse hook: the "look only" lock for a role that needs screenshots.

Chrome's `computer` tool takes screenshots, but it can also click and type. This lets through only the actions that
look. Anything else, and anything it can't read, is blocked (exit 2), so a page can't talk the role into a click.
"""
import json, sys

LOOK = {"screenshot", "zoom", "wait", "scroll", "scroll_to"}
try:
    action = json.load(sys.stdin)["tool_input"]["action"]
except Exception:
    action = None
if action not in LOOK:
    print("look only: %s is blocked. Use screenshot, zoom, wait or scroll." % action, file=sys.stderr)
    sys.exit(2)
