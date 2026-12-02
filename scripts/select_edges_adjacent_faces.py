# SPDX-License-Identifier: GPL-3.0-or-later
"""Select Edges Adjacent Faces - MFTK tool.

Selects the faces on both sides of the selected edges (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
DESELECT_TRIANGLES = True   # Leave triangles out of the selection. True / False | Default: True
# ===========================================================================


def select_edges_adjacent_faces() -> tuple[bool, str]:
    """Replace the edge selection with the faces around those edges. Returns (success, message)."""
    obj = bpy.context.active_object
    if obj is None or obj.type != 'MESH' or obj.mode != 'EDIT':
        success, message = False, "Select edges of a mesh in Edit Mode"
        return success, message

    bm = bmesh.from_edit_mesh(obj.data)
    bpy.ops.mesh.select_mode(type='EDGE')
    connected_faces = {face for edge in bm.edges if edge.select for face in edge.link_faces}
    if not connected_faces:
        success, message = False, "Select one or more edges with faces next to them"
        return success, message

    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.mesh.select_mode(type='FACE')
    count = 0
    for face in connected_faces:
        face.select = not (DESELECT_TRIANGLES and len(face.verts) == 3)
        count += face.select
    bmesh.update_edit_mesh(obj.data)

    success, message = True, f"Selected {count} faces"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*select_edges_adjacent_faces())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
