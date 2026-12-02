# SPDX-License-Identifier: GPL-3.0-or-later
"""Align Vertices Grid - MFTK tool.

Straightens a selected grid of vertices into clean rows and columns (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy
from mathutils import Vector

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
GRID_STYLE = 2.0          # Spacing style. Range: 1.0 - 4.0 | Default: 2.0
                          #   1 = keep the original (non-uniform) spacing
                          #   4 = perfectly equal squares; 2-3 blend between the two
RELAX_ITERATIONS = 200    # Smoothing passes for the inner vertices. Range: 1 - 1000 | Default: 200
                          #   (more = straighter grid, slower on big selections)
# ===========================================================================


def align_vertices_grid() -> tuple[bool, str]:
    """Straighten the selected grid of vertices. Returns (success, message)."""
    obj = bpy.context.edit_object
    if obj is None or obj.type != 'MESH':
        success, message = False, "You must be in Edit Mode on a Mesh"
        return success, message
    me = obj.data
    bm = bmesh.from_edit_mesh(me)
    sel_verts = [v for v in bm.verts if v.select]
    sel_edges = [e for e in bm.edges if e.select]
    if len(sel_verts) < 4:
        success, message = False, "Please select a grid area (at least 4 vertices)"
        return success, message
    # Convert the 1-4 scale into a 0.0 to 1.0 mathematical blend
    blend = (max(1.0, min(4.0, float(GRID_STYLE))) - 1.0) / 3.0
    # 1. Map topological connections
    adj = {v: [] for v in sel_verts}
    for e in sel_edges:
        if e.verts[0] in adj and e.verts[1] in adj:
            adj[e.verts[0]].append(e.verts[1])
            adj[e.verts[1]].append(e.verts[0])
    # 2. Find the 4 corners
    corners = [v for v in sel_verts if len(adj[v]) == 2]
    if len(corners) != 4:
        success, message = False, f"Found {len(corners)} corners instead of 4. Selection must be a closed grid without holes"
        return success, message
    # 3. Separate boundary and interior
    boundary_verts = set([v for v in sel_verts if len(adj[v]) < 4])
    interior_verts = set(sel_verts) - boundary_verts
    # 4. Trace the 4 outer boundaries
    boundaries = []
    visited_edges = set()
    for corner in corners:
        neighbors = [v for v in adj[corner] if v in boundary_verts]
        for n in neighbors:
            edge_key = frozenset([corner, n])
            if edge_key in visited_edges:
                continue
            path = [corner, n]
            visited_edges.add(edge_key)
            curr = n
            prev = corner
            while curr not in corners:
                next_verts = [v for v in adj[curr] if v in boundary_verts and v != prev]
                if not next_verts: break
                nxt = next_verts[0]
                visited_edges.add(frozenset([curr, nxt]))
                prev = curr
                curr = nxt
                path.append(curr)
            if path[-1] in corners:
                boundaries.append(path)
    # Store original positions for exact proportion calculations
    orig_co = {v: v.co.copy() for v in sel_verts}
    # 5. Straighten the 4 boundaries and apply the chosen GRID STYLE
    for path in boundaries:
        start_co = orig_co[path[0]]
        end_co = orig_co[path[-1]]
        total_len = sum((orig_co[path[k]] - orig_co[path[k-1]]).length for k in range(1, len(path)))
        total_steps = len(path) - 1
        curr_len = 0.0
        new_coords = [start_co]
        for k in range(1, len(path) - 1):
            curr_len += (orig_co[path[k]] - orig_co[path[k-1]]).length
            # Math for Style 1 (Proportional spacing)
            t_prop = curr_len / total_len if total_len > 0 else 0
            # Math for Style 4 (Uniform/Equal spacing)
            t_unif = k / total_steps
            # Blend the two based on your slider
            t = (t_prop * (1.0 - blend)) + (t_unif * blend)
            new_coords.append(start_co.lerp(end_co, t))
        new_coords.append(end_co)
        for k, v in enumerate(path):
            v.co = new_coords[k]
    # 6. Identify "Opposite Axes" for every interior vertex and apply GRID STYLE
    local_axes = {}
    for v in interior_verts:
        neighbors = adj[v]
        if len(neighbors) < 2:
            continue
        axes = []
        unpaired = set(neighbors)
        while len(unpaired) >= 2:
            best_pair = None
            min_dot = 1.0 
            for n1 in unpaired:
                for n2 in unpaired:
                    if n1 == n2: continue
                    vec1 = (orig_co[n1] - orig_co[v]).normalized()
                    vec2 = (orig_co[n2] - orig_co[v]).normalized()
                    dot = vec1.dot(vec2)
                    if dot < min_dot:
                        min_dot = dot
                        best_pair = (n1, n2)
            if best_pair and min_dot < -0.5: 
                n1, n2 = best_pair
                d1 = (orig_co[v] - orig_co[n1]).length
                d2 = (orig_co[v] - orig_co[n2]).length
                # Math for Style 1
                t_prop = d1 / (d1 + d2) if (d1 + d2) > 0 else 0.5
                # Math for Style 4 (Forcing the vertex exactly in the middle creates equal squares)
                t_unif = 0.5
                # Blend
                t = (t_prop * (1.0 - blend)) + (t_unif * blend)
                axes.append((n1, n2, t))
                unpaired.remove(n1)
                unpaired.remove(n2)
            else:
                break
        local_axes[v] = axes
    # 7. Iteratively straighten by forcing alignment on rails
    for _ in range(RELAX_ITERATIONS):
        new_co = {}
        for v in interior_verts:
            if v not in local_axes or not local_axes[v]:
                new_co[v] = v.co
                continue
            avg_pos = Vector((0, 0, 0))
            count = 0
            for n1, n2, t in local_axes[v]:
                target = n1.co.lerp(n2.co, t)
                avg_pos += target
                count += 1
            new_co[v] = avg_pos / count
        for v in interior_verts:
            v.co = new_co[v]
    bmesh.update_edit_mesh(me)
    success, message = True, f"Straightened a grid of {len(sel_verts)} vertices"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*align_vertices_grid())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
