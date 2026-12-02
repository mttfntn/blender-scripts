# SPDX-License-Identifier: GPL-3.0-or-later
"""Select Linked Collection Objects - MFTK tool.

Selects every object in the active object's collection.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def select_linked_collection_objects() -> tuple[bool, str]:
    """Select all objects that share the active object's (first) collection. Returns (success, message)."""
    if bpy.ops.object.mode_set.poll():
        bpy.ops.object.mode_set(mode='OBJECT')
    active_obj = bpy.context.active_object
    if active_obj is None:
        success, message = False, "There is no active object"
        return success, message
    if not active_obj.users_collection:
        success, message = False, f"'{active_obj.name}' is not in a collection"
        return success, message

    collection = active_obj.users_collection[0]
    bpy.ops.object.select_all(action='DESELECT')
    for obj in collection.objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = active_obj

    success, message = True, f"Selected {len(collection.objects)} objects in '{collection.name}'"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*select_linked_collection_objects())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
