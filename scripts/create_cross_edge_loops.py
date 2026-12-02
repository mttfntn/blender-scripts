# SPDX-License-Identifier: GPL-3.0-or-later
"""Create Cross Edge Loops - MFTK tool.

Cuts a cross of edge loops through the selected faces (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy
from mathutils.kdtree import KDTree

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
SELECT_SURROUNDING_FACES = False   # After the cut, select the faces around the new center vertex
                                   # instead of just the vertex. True / False | Default: False
# ===========================================================================


def create_cross_loop_cuts(face_select: bool = False) -> tuple[bool, str]:
    """Cut the edge rings through the selected faces once, then select the new center vertices
    (or the faces around them with `face_select`). Returns (success, message)."""
    obj = bpy.context.active_object
    if obj is None or obj.type != 'MESH':
        success, message = False, "Select a mesh object"
        return success, message
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type='FACE')

    mesh = bmesh.from_edit_mesh(obj.data)
    face_centers = [face.calc_center_median() for face in mesh.faces if face.select]
    if not face_centers:
        success, message = False, "Select one or more faces first"
        return success, message

    bpy.ops.mesh.region_to_loop()
    bpy.ops.mesh.select_edge_ring_multi()
    bpy.ops.mesh.subdivide(number_cuts=1)

    bpy.ops.mesh.select_mode(type='VERT')
    bpy.ops.mesh.select_all(action='DESELECT')

    # The new vertex in the middle of each old face sits at that face's center
    mesh = bmesh.from_edit_mesh(obj.data)
    mesh.verts.ensure_lookup_table()
    tree = KDTree(len(mesh.verts))
    for vert in mesh.verts:
        tree.insert(vert.co, vert.index)
    tree.balance()
    found = 0
    for center in face_centers:
        co, index, dist = tree.find(center)
        if index is not None and dist < 0.001:
            mesh.verts[index].select = True
            found += 1
    bmesh.update_edit_mesh(obj.data)

    if face_select:
        bpy.ops.mesh.select_more()
        bpy.ops.mesh.select_mode(type='FACE')

    success, message = True, f"Cut cross loops through {len(face_centers)} faces"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*create_cross_loop_cuts(SELECT_SURROUNDING_FACES))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
