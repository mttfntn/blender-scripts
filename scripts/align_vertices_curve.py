# SPDX-License-Identifier: GPL-3.0-or-later
"""Align Vertices Curve - MFTK tool.

Turns a selected open line of vertices into a clean arc (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy
import math

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def align_vertices_curve() -> tuple[bool, str]:
    """Turn the selected open line of vertices into an arc. Returns (success, message)."""
    obj = bpy.context.edit_object
    if obj is None or obj.type != 'MESH':
        success, message = False, "You must be in Edit Mode on a Mesh"
        return success, message
    me = obj.data
    bm = bmesh.from_edit_mesh(me)
    sel_verts = [v for v in bm.verts if v.select]
    sel_edges = [e for e in bm.edges if e.select]
    if len(sel_verts) < 3:
        success, message = False, "Please select at least 3 vertices forming a curve"
        return success, message
    # 1. Trace the topological line
    adj = {v: [] for v in sel_verts}
    for e in sel_edges:
        if e.verts[0] in adj and e.verts[1] in adj:
            adj[e.verts[0]].append(e.verts[1])
            adj[e.verts[1]].append(e.verts[0])
    endpoints = [v for v in sel_verts if len(adj[v]) == 1]
    if len(endpoints) != 2:
        success, message = False, "Selection must be a single, continuous open line of vertices"
        return success, message
    # 2. Sort the vertices from start to finish
    path = [endpoints[0]]
    curr = endpoints[0]
    prev = None
    while len(path) < len(sel_verts):
        next_verts = [v for v in adj[curr] if v != prev]
        if not next_verts: break
        nxt = next_verts[0]
        path.append(nxt)
        prev = curr
        curr = nxt
    # 3. Extract Start, Middle, and End points
    p1 = path[0].co
    p2 = path[len(path) // 2].co
    p3 = path[-1].co
    # 4. Calculate the 3D Center of the target circle
    a = (p3 - p2).length
    b = (p3 - p1).length
    c = (p2 - p1).length
    if a == 0 or b == 0 or c == 0:
        success, message = False, "Some points are overlapping"
        return success, message
    alpha = (a**2) * (b**2 + c**2 - a**2)
    beta = (b**2) * (a**2 + c**2 - b**2)
    gamma = (c**2) * (a**2 + b**2 - c**2)
    sum_bary = alpha + beta + gamma
    if abs(sum_bary) < 1e-6:
        success, message = False, "The 3 reference points form a straight line"
        return success, message
    center = (alpha * p1 + beta * p2 + gamma * p3) / sum_bary
    radius = (p1 - center).length
    # 5. Define the 2D plane geometry
    normal = (p2 - p1).cross(p3 - p1).normalized()
    u_axis = (p1 - center).normalized()
    v_axis = normal.cross(u_axis).normalized()
    # 6. Calculate the continuous angular position of every vertex
    angles = []
    for v in path:
        vec = (v.co - center).normalized()
        vec_planar = vec - (vec.dot(normal) * normal)
        vec_planar.normalize()
        angle = math.atan2(vec_planar.dot(v_axis), vec_planar.dot(u_axis))
        angles.append(angle)
    # Fix wrap-around issues (e.g., jumping from positive to negative pi)
    for i in range(1, len(angles)):
        while angles[i] - angles[i-1] > math.pi:
            angles[i] -= 2 * math.pi
        while angles[i] - angles[i-1] < -math.pi:
            angles[i] += 2 * math.pi
    # 7. Calculate Tangent Intersections!
    new_coords = {}
    # Lock the absolute start and end points to the target circle boundary
    new_coords[path[0]] = center + radius * (math.cos(angles[0]) * u_axis + math.sin(angles[0]) * v_axis)
    new_coords[path[-1]] = center + radius * (math.cos(angles[-1]) * u_axis + math.sin(angles[-1]) * v_axis)
    # For every inner vertex, calculate the tangent intersection of its adjacent segments
    for i in range(1, len(path) - 1):
        # The tangent points on the circle sit roughly halfway between the vertices
        t1 = (angles[i-1] + angles[i]) / 2.0
        t2 = (angles[i] + angles[i+1]) / 2.0
        # The intersection of those two tangent lines
        intersect_angle = (t1 + t2) / 2.0
        intersect_radius = radius / math.cos((t2 - t1) / 2.0)
        # Position the vertex at the mathematical intersection
        new_pos = center + intersect_radius * (math.cos(intersect_angle) * u_axis + math.sin(intersect_angle) * v_axis)
        new_coords[path[i]] = new_pos
    # Apply to mesh
    for v in path:
        v.co = new_coords[v]
    bmesh.update_edit_mesh(me)
    success, message = True, f"Aligned {len(path)} vertices to an arc"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*align_vertices_curve())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
