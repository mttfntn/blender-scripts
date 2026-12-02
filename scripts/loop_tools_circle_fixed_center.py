# SPDX-License-Identifier: GPL-3.0-or-later
"""Loop Tools Circle Fixed Center - MFTK tool.

Makes a selected closed edge loop a perfect circle without moving its center (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy
import math
import mathutils

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def loop_tools_circle_fixed_center() -> tuple[bool, str]:
    """Make the selected closed loop a circle around its own center. Returns (success, message)."""
    obj = bpy.context.active_object
    if not obj or obj.type != 'MESH' or obj.mode != 'EDIT':
        success, message = False, "You must be in Edit Mode on a Mesh object"
        return success, message
    bm = bmesh.from_edit_mesh(obj.data)
    selected_verts = [v for v in bm.verts if v.select]
    selected_edges = [e for e in bm.edges if e.select]
    if len(selected_verts) < 3 or len(selected_edges) < 3:
        success, message = False, "Please select a continuous edge loop"
        return success, message
    # 1. TOPOLOGICAL SORT
    vert_edges = {v: [] for v in selected_verts}
    for e in selected_edges:
        if e.verts[0] in vert_edges and e.verts[1] in vert_edges:
            vert_edges[e.verts[0]].append(e)
            vert_edges[e.verts[1]].append(e)
    for v, edges in vert_edges.items():
        if len(edges) != 2:
            success, message = False, "The selection is not a perfect closed loop"
            return success, message
    sorted_verts = [selected_verts[0]]
    current_v = selected_verts[0]
    prev_e = None
    while True:
        edges = vert_edges[current_v]
        next_e = edges[0] if edges[0] != prev_e else edges[1]
        next_v = next_e.other_vert(current_v)
        if next_v == sorted_verts[0]:
            break
        sorted_verts.append(next_v)
        current_v = next_v
        prev_e = next_e
    # 2. THE TRUE CENTER (Edge-Weighted)
    total_length = 0.0
    center = mathutils.Vector((0.0, 0.0, 0.0))
    for i in range(len(sorted_verts)):
        v_curr = sorted_verts[i].co
        v_next = sorted_verts[(i + 1) % len(sorted_verts)].co
        edge_length = (v_curr - v_next).length
        midpoint = (v_curr + v_next) / 2.0
        center += midpoint * edge_length
        total_length += edge_length
    center /= total_length
    # 3. 3D PLANE (Newell's Algorithm)
    normal = mathutils.Vector((0.0, 0.0, 0.0))
    for i in range(len(sorted_verts)):
        v1 = sorted_verts[i].co
        v2 = sorted_verts[(i + 1) % len(sorted_verts)].co
        normal.x += (v1.y - v2.y) * (v1.z + v2.z)
        normal.y += (v1.z - v2.z) * (v1.x + v2.x)
        normal.z += (v1.x - v2.x) * (v1.y + v2.y)
    normal.normalize()
    # 4. CALCULATE AVERAGE RADIUS
    avg_radius = sum((v.co - center).length for v in sorted_verts) / len(sorted_verts)
    # 5. UNIFORM SPACING
    ref_vec = sorted_verts[0].co - center
    ref_vec = (ref_vec - (ref_vec.dot(normal) * normal)).normalized()
    angle_step = (2.0 * math.pi) / len(sorted_verts)
    test_vec = sorted_verts[1].co - center
    test_vec = (test_vec - (test_vec.dot(normal) * normal)).normalized()
    if ref_vec.cross(test_vec).dot(normal) < 0:
        angle_step = -angle_step
    for i, v in enumerate(sorted_verts):
        rot_matrix = mathutils.Matrix.Rotation(i * angle_step, 4, normal)
        new_vec = (rot_matrix @ ref_vec) * avg_radius
        v.co = center + new_vec
    bmesh.update_edit_mesh(obj.data)
    success, message = True, f"Made a circle of {len(sorted_verts)} vertices"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*loop_tools_circle_fixed_center())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
