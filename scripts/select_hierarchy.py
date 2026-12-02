# SPDX-License-Identifier: GPL-3.0-or-later
"""Select Hierarchy - MFTK tool.

Adds all children of the selected objects to the selection.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def select_hierarchy() -> tuple[bool, str]:
    """Select the selected objects and all their children. Returns (success, message)."""
    if bpy.ops.object.mode_set.poll():
        bpy.ops.object.mode_set(mode='OBJECT')
    selected_objects = bpy.context.selected_objects
    if not selected_objects:
        success, message = False, "Select one or more objects first"
        return success, message

    hierarchy = set(selected_objects)
    for obj in selected_objects:
        hierarchy.update(obj.children_recursive)

    bpy.ops.object.select_all(action='DESELECT')
    for obj in hierarchy:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = selected_objects[-1]

    success, message = True, f"Selected {len(hierarchy)} objects"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*select_hierarchy())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
