# SPDX-License-Identifier: GPL-3.0-or-later
"""Align Vertices Linear - MFTK tool.

Lines up the selected vertices between the two farthest ones (Edit Mode, 3+ vertices).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy
from mathutils.geometry import intersect_point_line

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def align_vertices_linear() -> tuple[bool, str]:
    """Project the selected vertices onto the line through the two farthest ones. Returns (success, message)."""
    obj = bpy.context.edit_object
    if obj is None or obj.type != 'MESH':
        success, message = False, "Select vertices of a mesh in Edit Mode"
        return success, message
    me = obj.data
    bm = bmesh.from_edit_mesh(me)

    sel_verts = [v for v in bm.verts if v.select]
    if len(sel_verts) < 3:
        success, message = False, "Select at least 3 vertices"
        return success, message

    # Find the two extreme vertices (the farthest apart in the selection)
    max_dist = -1.0
    v_a = v_b = None
    for i, v1 in enumerate(sel_verts):
        for v2 in sel_verts[i + 1:]:
            dist = (v1.co - v2.co).length
            if dist > max_dist:
                max_dist, v_a, v_b = dist, v1, v2

    # Project every other vertex onto the line between them
    for v in sel_verts:
        if v is v_a or v is v_b:
            continue  # the extremes stay where they are
        # intersect_point_line returns the closest point on the line
        v.co = intersect_point_line(v.co, v_a.co, v_b.co)[0]

    bmesh.update_edit_mesh(me)
    success, message = True, f"Aligned {len(sel_verts)} vertices"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*align_vertices_linear())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
