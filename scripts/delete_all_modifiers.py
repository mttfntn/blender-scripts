# SPDX-License-Identifier: GPL-3.0-or-later
"""Delete All Modifiers - MFTK tool.

Removes every modifier of the selected objects without applying them.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def delete_all_modifiers() -> tuple[bool, str]:
    """Clear the modifier stack of each selected object. Returns (success, message)."""
    selected_objs = bpy.context.selected_objects
    if not selected_objs:
        success, message = False, "Select one or more objects first"
        return success, message

    deleted = 0
    for obj in selected_objs:
        deleted += len(obj.modifiers)
        obj.modifiers.clear()

    success, message = True, f"Deleted {deleted} modifiers"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*delete_all_modifiers())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
