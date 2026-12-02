# SPDX-License-Identifier: GPL-3.0-or-later
"""Switch To Edit Mode - MFTK tool.

Enters Edit Mode with the given select mode and returns the previous select mode.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
SELECT_MODE = 'Vertex'   # Options: 'Vertex', 'Edge', 'Face' | Default: 'Vertex'
# ===========================================================================

_MODES = {
    'Vertex': (True, False, False),
    'Edge': (False, True, False),
    'Face': (False, False, True),
}


def edit_mode_switch(select_mode: str = "Vertex") -> str:
    """Enter Edit Mode with `select_mode` ('Vertex', 'Edge' or 'Face'; empty = 'Vertex').
    Returns the select mode that was active before, to switch back later."""
    current = bpy.context.tool_settings.mesh_select_mode
    previous_mode = 'Vertex' if current[0] else 'Edge' if current[1] else 'Face' if current[2] else None

    if bpy.context.object.mode != 'EDIT':
        bpy.ops.object.mode_set(mode='EDIT')
    if select_mode in _MODES or not select_mode:
        bpy.context.tool_settings.mesh_select_mode = _MODES[select_mode or 'Vertex']
    return previous_mode


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    previous = edit_mode_switch(SELECT_MODE)
    print(f"Edit Mode, {SELECT_MODE} select (was {previous})")


if __name__ == "__main__":
    main()
