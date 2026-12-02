# SPDX-License-Identifier: GPL-3.0-or-later
"""Extrude Along Arc Projection (Curved) - MFTK tool.

Extrudes the selected edges continuing the curvature of the mesh (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
EXTRUSION_LENGTH = 0.5      # Extrusion distance (scene units). Range: any value, usually 0.01 - 10.0 | Default: 0.5
CURVE_CONTINUITY = 0.1      # How straight the incoming edge flow must be to keep curving; below this
                            # the extrusion goes straight. Range: -1.0 - 1.0 | Default: 0.1
# ===========================================================================


def extrude_along_arc_projection_curved(length: float = 0.5) -> tuple[bool, str]:
    """Extrude the selected edges, continuing the curvature of the mesh. Returns (success, message)."""
    obj = bpy.context.edit_object
    if obj is None or obj.type != 'MESH':
        success, message = False, "Select edges of a mesh in Edit Mode"
        return success, message
    me = obj.data
    bm = bmesh.from_edit_mesh(me)
    selected_edges = [e for e in bm.edges if e.select]
    selected_verts = [v for v in bm.verts if v.select]
    if not selected_edges:
        success, message = False, "Select an edge loop or segment first"
        return success, message

    # Direction for each vertex: continue the curve of the incoming edge flow
    offsets = {}
    for v0 in selected_verts:
        unselected_edges = [e for e in v0.link_edges if not e.select]
        if not unselected_edges:
            offsets[v0] = v0.normal * length
            continue
        e1 = unselected_edges[0]
        v_minus_1 = e1.other_vert(v0)
        dir2 = (v0.co - v_minus_1.co).normalized()

        # The vertex before v_minus_1 that continues the line best
        best_v_minus_2, best_dot = None, -2.0
        for e2 in v_minus_1.link_edges:
            if e2 == e1:
                continue
            v_cand = e2.other_vert(v_minus_1)
            dot = dir2.dot((v_minus_1.co - v_cand.co).normalized())
            if dot > best_dot:
                best_dot, best_v_minus_2 = dot, v_cand

        if best_v_minus_2 and best_dot > CURVE_CONTINUITY:
            # Turn by the same angle as the previous segment did
            dir1 = (v_minus_1.co - best_v_minus_2.co).normalized()
            dir3 = dir2.copy()
            dir3.rotate(dir1.rotation_difference(dir2))
            offsets[v0] = dir3 * length
        else:
            offsets[v0] = dir2 * length

    count = _extrude_and_move(bm, me, selected_edges, offsets)
    success, message = True, f"Extruded {count} vertices by {length:g}"
    return success, message


def _extrude_and_move(bm, me, selected_edges, offsets):
    """Extrude the edges, move each new vertex by the offset of the vertex it came from,
    and select the new edge loop."""
    extruded = bmesh.ops.extrude_edge_only(bm, edges=selected_edges)
    new_verts = [ele for ele in extruded['geom'] if isinstance(ele, bmesh.types.BMVert)]

    # Each new vertex is joined by an edge to the vertex it was extruded from
    for nv in new_verts:
        for edge in nv.link_edges:
            source = edge.other_vert(nv)
            if source in offsets:
                nv.co += offsets[source]
                break

    # Select only the new edge loop
    for elem in (*bm.verts, *bm.edges, *bm.faces):
        elem.select = False
    for nv in new_verts:
        nv.select = True
    for e in bm.edges:
        if e.verts[0].select and e.verts[1].select:
            e.select = True
    bm.select_flush(True)

    # Recalculate normals so the new faces aren't shaded black
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.update_edit_mesh(me)
    return len(new_verts)


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*extrude_along_arc_projection_curved(EXTRUSION_LENGTH))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
