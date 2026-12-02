# SPDX-License-Identifier: GPL-3.0-or-later
"""Turn On Modifiers - MFTK tool.

Turns on every modifier of the selected objects.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
AFFECT_VIEWPORT = True   # Turn on the modifiers in the viewport. True / False | Default: True
AFFECT_RENDER = True     # Turn on the modifiers in renders. True / False | Default: True
# ===========================================================================


def turn_on_modifiers() -> tuple[bool, str]:
    """Set the viewport / render visibility of all modifiers of the selected objects. Returns (success, message)."""
    selected_objs = bpy.context.selected_objects
    if not selected_objs:
        success, message = False, "Select one or more objects first"
        return success, message

    count = 0
    for obj in selected_objs:
        for mod in obj.modifiers:
            if AFFECT_VIEWPORT:
                mod.show_viewport = True
            if AFFECT_RENDER:
                mod.show_render = True
            count += 1

    success, message = True, f"Turned on {count} modifiers"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*turn_on_modifiers())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
