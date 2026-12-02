# SPDX-License-Identifier: GPL-3.0-or-later
"""Origin To Selection - MFTK tool.

Moves the origin of the active object to the Edit Mode selection. The 3D cursor,
the object selection and Edit Mode are kept as they were.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def origin_to_selection() -> tuple[bool, str]:
    """Move the active object's origin to the center of its Edit Mode selection. Returns (success, message)."""
    obj = bpy.context.view_layer.objects.active
    if obj is None or obj.type != 'MESH' or obj.mode != 'EDIT':
        success, message = False, "Select vertices of a mesh in Edit Mode"
        return success, message
    obj.update_from_editmode()
    if not any(v.select for v in obj.data.vertices):
        success, message = False, "Select the vertices to put the origin on"
        return success, message

    cursor = bpy.context.scene.cursor
    stored_cursor = cursor.location.copy()

    # 1. Put the 3D cursor on the selection (needs a 3D Viewport)
    with bpy.context.temp_override(**_view3d_override()):
        bpy.ops.view3d.snap_cursor_to_selected()

    # 2. Object Mode, and set the origin of the active object only
    bpy.ops.object.mode_set(mode='OBJECT')
    selected = [o for o in bpy.context.view_layer.objects if o.select_get()]
    for o in selected:
        o.select_set(o == obj)
    obj.select_set(True)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')

    # 3. Restore the selection, Edit Mode and the 3D cursor
    for o in selected:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    cursor.location = stored_cursor

    success, message = True, f"Moved the origin of '{obj.name}' to the selection"
    return success, message


def _view3d_override():
    """Nothing if the current area is a 3D Viewport, else the first one (when run from the Text Editor)."""
    if bpy.context.area and bpy.context.area.type == 'VIEW_3D':
        return {}
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            return {'area': area, 'region': next(r for r in area.regions if r.type == 'WINDOW')}
    raise RuntimeError("Origin to Selection needs a 3D Viewport in this window")


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*origin_to_selection())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
