# SPDX-License-Identifier: GPL-3.0-or-later
"""Radial Connection Reduction - MFTK tool.

Select a loop of vertices (with an active vertex) in Edit Mode. The script can
first extrude the loop, then halves the number of radial connections: every
other vertex is dissolved and the faces are rebuilt as quads.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy
from mathutils import Vector

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
EXTRUSION = "No Extrusion"     # Extrude the loop first. Options: "No Extrusion", "Linear", "Curved", "Perpendicular" | Default: "No Extrusion"
WIDTH = 0.25                   # Extrusion distance (scene units), unused with "No Extrusion". Range: any value, usually 0.01 - 10.0 | Default: 0.25
OFFSET_1 = 0                   # Which vertex the first "every other vertex" pass starts from. Range: 0 - 1 (higher values repeat) | Default: 0
OFFSET_2 = 0                   # Same for the second pass. Range: 0 - 1 (higher values repeat) | Default: 0
PARALLEL_THRESHOLD = 0.6       # "Linear" extrusion: see extrude_along_edge_flow_linear.py. Range: 0.0 - 1.0 | Default: 0.6
CURVE_CONTINUITY = 0.1         # "Curved" extrusion: see extrude_along_arc_projection_curved.py. Range: -1.0 - 1.0 | Default: 0.1
VERBOSE = False                # Print every step to the system console (for debugging). True / False | Default: False
# ===========================================================================

_TEMP_GROUP = 'MFTK_Temp_StoreVerts_RCR_01'   # temporary vertex group, removed at the end


def run_radial_connection_reduction(extrusion: str = "No Extrusion", width: float = 0.25, offset_1: int = 0, offset_2: int = 0) -> tuple[bool, str]:
    """Optionally extrude the selected loop, then reduce its radial connections. Returns (success, message)."""
    obj = bpy.context.active_object
    if obj is None or obj.type != 'MESH' or obj.mode != 'EDIT':
        success, message = False, "Select a vertex loop of a mesh in Edit Mode"
        return success, message
    bm = bmesh.from_edit_mesh(obj.data)
    if not any(v.select for v in bm.verts):
        success, message = False, "Select a vertex loop first"
        return success, message
    if not isinstance(bm.select_history.active, bmesh.types.BMVert):
        success, message = False, "Click one vertex of the loop to make it active"
        return success, message

    extrude = {"Linear": extrude_along_edge_flow_linear, "Curved": extrude_along_arc_projection_curved,
               "Perpendicular": extrude_along_perpendicular_normals}.get(extrusion)
    try:
        if extrude:
            ok, msg = extrude(width)
            if not ok:
                success, message = False, msg
                return success, message
        radial_connection_reduction(offset_1, offset_2)
    finally:
        # Never leave the temporary vertex group behind, even if something failed
        group = obj.vertex_groups.get(_TEMP_GROUP)
        if group:
            if obj.mode == 'EDIT':
                bpy.ops.object.mode_set(mode='OBJECT')
                obj.vertex_groups.remove(group)
                bpy.ops.object.mode_set(mode='EDIT')
            else:
                obj.vertex_groups.remove(group)

    done = "Extruded and reduced" if extrude else "Reduced"
    success, message = True, f"{done} the radial connections"
    return success, message


# ---------------------------------------------------------------------------
# Reduction
# ---------------------------------------------------------------------------

def radial_connection_reduction(offset_1: int = 0, offset_2: int = 0):
    """Halve the radial connections of the selected vertex loop (needs an active vertex)."""
    go_to_edit_mode('Vertex')
    # Get the active object
    obj = bpy.context.active_object
    # Ensure the object is a mesh
    if obj and obj.type == 'MESH':
        me = obj.data
        selected_verts = []
        # Check the mode and get selected vertices accordingly
        if obj.mode == 'EDIT':
            # Get BMesh representation
            bm = bmesh.from_edit_mesh(me)
            selected_verts = [v.index for v in bm.verts if v.select]
        if selected_verts:
            # Name of the vertex group
            vg_name = 'MFTK_Temp_StoreVerts_RCR_01'
            # Delete the vertex group if it exists
            if vg_name in obj.vertex_groups:
                vg = obj.vertex_groups[vg_name]
                obj.vertex_groups.remove(vg)
            # Create a new vertex group with the specified name
            vg = obj.vertex_groups.new(name=vg_name)
            # Store the original mode to restore later
            original_mode = obj.mode
            # Switch to Object mode to assign vertex groups
            if obj.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            # Assign the selected vertices to the vertex group with weight 1.0
            vg.add(selected_verts, 1.0, 'REPLACE')
            # Restore the original mode
            bpy.ops.object.mode_set(mode=original_mode)
    bpy.ops.mesh.select_nth('INVOKE_DEFAULT', skip=1, nth=1, offset=offset_1)
    bpy.ops.mesh.dissolve_verts('INVOKE_DEFAULT', )
    # Get the active object
    obj = bpy.context.active_object
    # Ensure the object is a mesh and the vertex group exists
    if obj and obj.type == 'MESH' and 'MFTK_Temp_StoreVerts_RCR_01' in obj.vertex_groups:
        # Make the stored group active
        vg = obj.vertex_groups['MFTK_Temp_StoreVerts_RCR_01']
        obj.vertex_groups.active = vg
        # Deselect all vertices
        bpy.ops.mesh.select_all(action='DESELECT')
        # Select the vertices from the active vertex group
        bpy.ops.object.vertex_group_select()
    with bpy.context.temp_override(**_view3d_override()):
        bpy.ops.mesh.select_nth('INVOKE_DEFAULT', skip=1, nth=1, offset=offset_2)
    # Ensure we're in Edit Mode and have an active mesh object
    if bpy.context.mode != 'EDIT_MESH':
        raise ValueError("Please enter Edit Mode before running the script.")
    obj = bpy.context.active_object
    if obj is None or obj.type != 'MESH':
        raise ValueError("Please select a mesh object.")
    # Get the BMesh representation of the mesh
    bm = bmesh.from_edit_mesh(obj.data)
    # Get all selected vertices
    selected_vertices = [v for v in bm.verts if v.select]
    _log(f"Processing {len(selected_vertices)} selected vertices.")
    # Process each selected vertex individually
    for vertex1 in selected_vertices:
        _log(f"\nSelected Vertex 1: {vertex1.index}")
        # Find the edge connected to vertex1 that is shared by exactly two faces
        edge_shared_by_two_faces = None
        for edge in vertex1.link_edges:
            if len(edge.link_faces) == 2:
                edge_shared_by_two_faces = edge
                break
        if edge_shared_by_two_faces is None:
            _log(f"Vertex {vertex1.index} does not have an edge shared by exactly two faces; skipping.")
            continue
        _log(f"Edge shared by two faces: {edge_shared_by_two_faces.index}")
        # Identify vertex2 connected to vertex1 through the edge shared by two faces
        vertex2 = edge_shared_by_two_faces.other_vert(vertex1)
        _log(f"Identified Vertex 2: {vertex2.index}")
        # Find faces that include both vertex1 and vertex2
        shared_faces = [face for face in vertex1.link_faces if vertex2 in face.verts]
        if not shared_faces:
            _log(f"No shared faces found between Vertex {vertex1.index} and Vertex {vertex2.index}; skipping.")
            continue
        # For each shared face, find vertex3 connected to vertex2 (excluding vertex1)
        for face in shared_faces:
            if len(face.verts) != 5:
                _log(f"Face {face.index} is not a pentagon; skipping.")
                continue
            # Find vertex3 in the face:
            # vertex3 is connected to vertex2, is in the face, and is not vertex1
            vertex3 = None
            for v in face.verts:
                if v != vertex1 and v != vertex2:
                    # Check if v is connected to vertex2
                    if any(e for e in v.link_edges if vertex2 in e.verts):
                        vertex3 = v
                        break
            if vertex3 is None:
                _log(f"No suitable Vertex 3 found in Face {face.index}; skipping.")
                continue
            _log(f"In Face {face.index}, connecting Vertex {vertex1.index} to Vertex {vertex3.index}")
            # Check if edge already exists between vertex1 and vertex3
            if not any(edge for edge in vertex1.link_edges if vertex3 in edge.verts):
                # Connect the two vertices by adding an edge, similar to pressing 'J'
                try:
                    bmesh.ops.connect_vert_pair(bm, verts=[vertex1, vertex3])
                    _log(f"Connected Vertex {vertex1.index} to Vertex {vertex3.index}")
                except Exception as e:
                    _log(f"Error connecting Vertex {vertex1.index} to Vertex {vertex3.index}: {e}")
            else:
                _log(f"Edge already exists between Vertex {vertex1.index} and Vertex {vertex3.index}; skipping.")
    # Update the mesh to reflect changes
    bmesh.update_edit_mesh(obj.data)
    _log("\nScript execution completed.")
    # Get the active object
    obj = bpy.context.active_object
    # Ensure the object is a mesh and the vertex group exists
    if obj and obj.type == 'MESH' and 'MFTK_Temp_StoreVerts_RCR_01' in obj.vertex_groups:
        # Make the stored group active
        vg = obj.vertex_groups['MFTK_Temp_StoreVerts_RCR_01']
        obj.vertex_groups.active = vg
        # Deselect all vertices
        bpy.ops.mesh.select_all(action='DESELECT')
        # Select the vertices from the active vertex group
        bpy.ops.object.vertex_group_select()
    bpy.ops.mesh.select_more('INVOKE_DEFAULT', )
    go_to_edit_mode('Face')
    # Ensure we are in Edit Mode
    if bpy.context.mode != 'EDIT_MESH':
        bpy.ops.object.mode_set(mode='EDIT')
    # Get the active mesh and create a BMesh representation
    obj = bpy.context.active_object
    me = obj.data
    bm = bmesh.from_edit_mesh(me)
    # Create a set to keep track of processed edges
    processed_edges = set()
    # Iterate over all edges in the mesh
    for edge in bm.edges:
        if edge in processed_edges:
            continue
        # Check if the edge is shared between exactly two faces
        if len(edge.link_faces) == 2:
            face1, face2 = edge.link_faces
            # Check if both faces are selected triangles
            if (face1.select and face2.select) and (len(face1.verts) == 3 and len(face2.verts) == 3):
                # Dissolve the edge to merge the two triangles into a quad
                bmesh.ops.dissolve_edges(bm, edges=[edge], use_verts=False)
                processed_edges.add(edge)
    # Update the mesh
    bmesh.update_edit_mesh(me)
    # Get the active object
    obj = bpy.context.active_object
    # Ensure the object is a mesh and the vertex group exists
    if obj and obj.type == 'MESH' and 'MFTK_Temp_StoreVerts_RCR_01' in obj.vertex_groups:
        # Make the stored group active
        vg = obj.vertex_groups['MFTK_Temp_StoreVerts_RCR_01']
        obj.vertex_groups.active = vg
        # Switch to Edit Mode
        bpy.ops.object.mode_set(mode='EDIT')
        # Deselect all vertices
        bpy.ops.mesh.select_all(action='DESELECT')
        # Select the vertices from the active vertex group
        bpy.ops.object.vertex_group_select()
        # Delete the vertex group
        obj.vertex_groups.remove(vg)
        # Switch back to Edit Mode
        bpy.ops.object.mode_set(mode='EDIT')


def go_to_edit_mode(select_mode: str = "Vertex"):
    """Enter Edit Mode with 'Vertex', 'Edge' or 'Face' select mode."""
    if bpy.context.object.mode != 'EDIT':
        bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_mode(type={'Vertex': 'VERT', 'Edge': 'EDGE', 'Face': 'FACE'}[select_mode])


def _view3d_override():
    """Nothing if the current area is a 3D Viewport, else the first one (when run from the Text Editor)."""
    if bpy.context.area and bpy.context.area.type == 'VIEW_3D':
        return {}
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            return {'area': area, 'region': next(r for r in area.regions if r.type == 'WINDOW')}
    raise RuntimeError("Radial Connection Reduction needs a 3D Viewport in this window")


def _log(*args):
    if VERBOSE:
        print(*args)


# ---------------------------------------------------------------------------
# Extrusions (same as the extrude-along-*.py scripts)
# ---------------------------------------------------------------------------

def extrude_along_edge_flow_linear(length: float = 0.5) -> tuple[bool, str]:
    """Extrude the selected edges straight along the edge flow. Returns (success, message)."""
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

    # Direction for each vertex: along the unselected edges that are not parallel to the selection
    offsets = {}
    for v in selected_verts:
        sel_dirs = [(e.other_vert(v).co - v.co).normalized() for e in v.link_edges if e.select]
        flow_edges = []
        for e in v.link_edges:
            if e.select:
                continue
            cand_dir = (e.other_vert(v).co - v.co).normalized()
            # |dot| close to 1 = parallel; above PARALLEL_THRESHOLD the edge belongs to the ring itself
            if not any(abs(cand_dir.dot(s_dir)) > PARALLEL_THRESHOLD for s_dir in sel_dirs):
                flow_edges.append(e)
        if flow_edges:
            direction = Vector((0.0, 0.0, 0.0))
            for e in flow_edges:
                direction += (v.co - e.other_vert(v).co).normalized()
            direction.normalize()
        else:
            direction = v.normal.copy()
        offsets[v] = direction * length

    count = _extrude_and_move(bm, me, selected_edges, offsets)
    success, message = True, f"Extruded {count} vertices by {length:g}"
    return success, message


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
    show_result(*run_radial_connection_reduction(EXTRUSION, WIDTH, OFFSET_1, OFFSET_2))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
