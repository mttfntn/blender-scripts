# SPDX-License-Identifier: GPL-3.0-or-later
"""Select Cross Faces Edge Rings - MFTK tool.

Selects the edge rings crossing the selected faces in U and V (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def select_cross_faces_edge_rings() -> tuple[bool, str]:
    """Turn the selected faces into their border loop, then select the edge rings through it. Returns (success, message)."""
    obj = bpy.context.active_object
    if obj is None or obj.type != 'MESH':
        success, message = False, "Select a mesh object"
        return success, message
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='FACE')
    if obj.data.total_face_sel == 0:
        success, message = False, "Select one or more faces first"
        return success, message

    bpy.ops.mesh.region_to_loop()            # face selection -> its border edges
    bpy.ops.mesh.select_edge_ring_multi()    # edge rings through those edges

    success, message = True, f"Selected {obj.data.total_edge_sel} edges"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*select_cross_faces_edge_rings())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
