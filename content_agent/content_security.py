"""Security policy for the content agent.

1. FILESYSTEM_PERMISSIONS: limits what the agent's built-in file tools
   (ls, read_file, glob, grep, write_file, edit_file) can touch.
   Rules are evaluated top to bottom and the FIRST match wins.
   Paths are virtual: "/" is the project root (BASE_DIR).

2. INTERRUPT_ON: tools with external side effects that need human approval.
"""
from deepagents import FilesystemPermission

FILESYSTEM_PERMISSIONS = [
    # --- secrets: never readable or writable by the agent ---
    FilesystemPermission(
        operations=["read", "write"],
        paths=["/.env", "/.env.*", "/**/.env", "/**/.env.*", "/credentials/**", "/.git/**", "/.venv/**"],
        mode="deny",
    ),
    # --- the only place the agent may write ---
    FilesystemPermission(
        operations=["write"],
        paths=["/output/**"],
        mode="allow",
    ),
    # --- everything else is read-only (code, briefs, skills, copy deck) ---
    FilesystemPermission(
        operations=["write"],
        paths=["/**"],
        mode="deny",
    ),
]

# Tools that publish or write to external systems. The run pauses before
# they execute, and a human must approve, edit, or reject the call.
INTERRUPT_ON = {
    "schedule_social_post": True,
    "save_content_calendar_to_sheets": True,
}
