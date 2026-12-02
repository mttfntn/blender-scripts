# SPDX-License-Identifier: GPL-3.0-or-later
"""Extrude Along Perpendicular Normals - MFTK tool.

Extrudes the selected edges along the vertex normals (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
EXTRUSION_LENGTH = 0.5      # Extrusion distance (scene units). Range: any value, usually 0.01 - 10.0 | Default: 0.5
                            # Negative values (e.g. -0.5) extrude inward instead of outward
# ===========================================================================


def extrude_along_perpendicular_normals(length: float = 0.5) -> tuple[bool, str]:
    """Extrude the selected edges along the vertex normals. Returns (success, message)."""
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

    # Direction for each vertex: its normal (perpendicular to the surface)
    offsets = {v: v.normal.copy() * length for v in selected_verts}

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
    show_result(*extrude_along_perpendicular_normals(EXTRUSION_LENGTH))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
