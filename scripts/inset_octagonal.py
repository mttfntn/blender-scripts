# SPDX-License-Identifier: GPL-3.0-or-later
"""Inset Octagonal - standalone script (from MFTK).

Creates the classic octagonal inset with three extrusions from the selected vertices.
Requires the LoopTools add-on (Edit > Preferences > Get Extensions > LoopTools).
Run it from Blender's Text Editor (Alt P) with the mesh in Edit Mode.
Change the settings below to adjust the result.
"""


import bmesh
import bpy

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
SIZE = 50.0                    # Octagon size, % of the edges around each vertex. Range: 0.001 - 100.0 | Default: 50.0
EDGE_SLIDE = 0.25              # Slide of the first ring along the edges. Range: 0.0 - 1.0 | Default: 0.25
FIRST_INSET = 10.0             # First inset, %. Range: 0.0 - 100.0 | Default: 10.0
DEPTH = 3.0                    # Depth multiplier for the three extrusions. Range: any value (negative = outward) | Default: 3.0
EXTRUSION_1 = 1.0              # Share of the depth for extrusion 1. Range: >= 0.0 | Default: 1.0
EXTRUSION_2 = 5.0              # Share of the depth for extrusion 2. Range: >= 0.0 | Default: 5.0
EXTRUSION_3 = 1.0              # Share of the depth for extrusion 3. Range: >= 0.0 | Default: 1.0
SECOND_INSET = 20.0            # Inset of the bottom face. Range: 0.0 - 100.0 | Default: 20.0
EXTRUDE_USING_NORMALS = False  # Extrude along the face normals instead of straight down. True / False | Default: False

# ---------------------------------------------------------------------------
# Helpers (ported from MFTK)
# ---------------------------------------------------------------------------

def bevel_vertex_octagonal(Factor):
    Factor = Factor

    def bevel_vertices_by_percentage(factor, segments=2, shape=0.1):
        # Ensure that the factor is within the range 0-100
        factor = max(0, min(100, factor))
        # Get the current mesh and object
        obj = bpy.context.active_object
        me = obj.data
        # Get a BMesh representation
        bm = bmesh.from_edit_mesh(me)
        # Get all selected vertices
        selected_verts = [v for v in bm.verts if v.select]
        if not selected_verts:
            print("Please select at least one vertex.")
            return
        # Store the original positions of the vertices
        original_vertex_positions = [v.co.copy() for v in selected_verts]
        # Bevel the selected vertices using the percentage factor
        bmesh.ops.bevel(
            bm, 
            offset_type='PERCENT',
            geom=selected_verts, 
            offset=factor, 
            segments=segments, 
            profile=shape, 
            affect='VERTICES'
        )
        # Update the mesh
        bmesh.update_edit_mesh(me)
        # Deselect all vertices
        for v in bm.verts:
            v.select = False
        # Reselect the vertices closest to their original positions
        for original_position in original_vertex_positions:
            closest_vert = min(bm.verts, key=lambda v: (v.co - original_position).length)
            closest_vert.select = True
            # Find the vertices connected to this vertex (the 'cross' vertices)
            cross_vertices = [edge.other_vert(closest_vert) for edge in closest_vert.link_edges]
            # For each of these vertices, connect them to the vertex 2 indices ahead in their respective hexagonal faces
            for cross_vert in cross_vertices:
                for face in cross_vert.link_faces:
                    if len(face.verts) == 6:  # Only process hexagonal faces
                        verts = list(face.verts)
                        index = verts.index(cross_vert)
                        # Connect this vertex to the one 2 indices ahead
                        bmesh.ops.connect_verts(bm, verts=[verts[index], verts[(index + 3) % 6]])
        # Update the mesh selection in Blender
        bmesh.update_edit_mesh(me)
    # Example usage: Bevel the selected vertices by 50% with 2 segments and a shape factor of 0.1
    bevel_vertices_by_percentage(factor=Factor, segments=2, shape=0.1)

def edit_mode_switch(select_mode):
    """Enter Edit Mode with 'Vertex', 'Edge' or 'Face' select mode."""
    if bpy.context.object.mode != 'EDIT':
        bpy.ops.object.mode_set(mode='EDIT')
    bpy.context.tool_settings.mesh_select_mode = {
        'Vertex': (True, False, False),
        'Edge': (False, True, False),
        'Face': (False, False, True),
    }[select_mode or 'Vertex']

def select_vertices_connected_edges():
    edit_mode_switch('Vertex')

    def custom_select_more_without_face_steps():
        obj = bpy.context.object
        if obj is None or obj.type != 'MESH' or bpy.context.mode != 'EDIT_MESH':
            return
        bm = bmesh.from_edit_mesh(obj.data)
        original_vertices = {v for v in bm.verts if v.select}
        for edge in bm.edges:
            if not edge.select and (edge.verts[0] in original_vertices or edge.verts[1] in original_vertices):
                edge.select = True
        for edge in bm.edges:
            if edge.select and not (edge.verts[0] in original_vertices or edge.verts[1] in original_vertices):
                edge.select = False
        bmesh.update_edit_mesh(obj.data)
    custom_select_more_without_face_steps()
    edit_mode_switch('Edge')

def select_edges_adjacent_faces():

    def select_faces_around_edges_and_deselect_tris():
        obj = bpy.context.active_object
        if obj and obj.mode == 'EDIT':
            bpy.ops.object.mode_set(mode='EDIT')
            bm = bmesh.from_edit_mesh(obj.data)
            bpy.ops.mesh.select_mode(type="EDGE")
            selected_edges = [edge for edge in bm.edges if edge.select]
            connected_faces = set()
            for edge in selected_edges:
                for face in edge.link_faces:
                    connected_faces.add(face)
            bpy.ops.mesh.select_all(action='DESELECT')
            bpy.ops.mesh.select_mode(type="FACE")
            for face in connected_faces:
                face.select = True
            for face in connected_faces:
                if len(face.verts) == 3:
                    face.select = False
            bmesh.update_edit_mesh(obj.data)
    select_faces_around_edges_and_deselect_tris()

def map_range(Value, Old_Min, Old_Max, New_Min, New_Max):
    value = Value
    or_min = Old_Min
    or_max = Old_Max
    tar_min = New_Min
    tar_max = New_Max
    mapped_value = None
    # Set the original range and the target range
    original_range = (or_min, or_max)
    target_range = (tar_min, tar_max)
    # Map the value to the target range
    mapped_value = (value - original_range[0]) * (target_range[1] - target_range[0]) / (original_range[1] - original_range[0]) + target_range[0]
    return mapped_value

def select_margin_edges():

    def select_margin_edges():
        if bpy.context.object.mode != 'EDIT':
            bpy.ops.object.mode_set(mode='EDIT')
        obj = bpy.context.object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)
        for edge in bm.edges:
            edge.select = False
        for edge in bm.edges:
            linked_faces = [f for f in edge.link_faces if f.select]
            if len(linked_faces) == 1:
                edge.select = True
        bmesh.update_edit_mesh(me)
        bpy.ops.mesh.select_mode(type='EDGE')
    select_margin_edges()

def edge_slide(Factor):
    EdgeSlide = Factor

    def edge_slide(factor=0.5):
        if bpy.context.mode != 'EDIT_MESH':
            bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.transform.edge_slide(value=factor)
     # Adjust this value to set the slide amount (-1.0 to 1.0, stock 0.5).
    slide_factor = EdgeSlide
    edge_slide(factor=slide_factor)

def store_edges_indices():
    selected_edge_indices = None
    if bpy.context.object.mode != 'EDIT':
        bpy.ops.object.mode_set(mode='EDIT')
    obj = bpy.context.active_object
    mesh = obj.data
    bpy.ops.mesh.select_mode(type="EDGE")
    bm = bmesh.from_edit_mesh(mesh)
    selected_edge_indices = []
    for edge in bm.edges:
        if edge.select:
            selected_edge_indices.append(edge.index)
    return selected_edge_indices

def select_edges_from_indices(List):
    # The array of edge indices to select
    edge_indices_to_select = List
    # Get the active object (assumed to be a mesh and in Edit Mode)
    obj = bpy.context.active_object
    # Get the BMesh representation of the mesh
    mesh = bmesh.from_edit_mesh(obj.data)
    # Ensure the lookup table is updated
    mesh.edges.ensure_lookup_table()
    # Deselect all edges
    for edge in mesh.edges:
        edge.select = False
    # Select edges with the specified indices
    for index in edge_indices_to_select:
        if index < len(mesh.edges):  # Check to avoid index errors
            mesh.edges[index].select = True
    # Update the mesh to reflect the changes
    bmesh.update_edit_mesh(obj.data)

def loop_tools_circle():
    edge_length = None

    def loop_tools_circle_and_measure_edge():
        if bpy.context.object.mode != 'EDIT':
            bpy.ops.object.mode_set(mode='EDIT')
        try:
            bpy.ops.mesh.looptools_circle()
        except RuntimeError:
            return
        obj = bpy.context.active_object
        bm = bmesh.from_edit_mesh(obj.data)
        selected_edges = [edge for edge in bm.edges if edge.select]
        if not selected_edges:
            return
        selected_edge = selected_edges[0]
        edge_length = selected_edge.calc_length()
        return edge_length
    edge_length = loop_tools_circle_and_measure_edge()
    return edge_length

def inset(inset_factor):
    InsetValue = inset_factor

    def inset_faces_by_percentage(obj, percentage):
        me = obj.data
        # Create a BMesh from the mesh
        bm = bmesh.from_edit_mesh(me)
        # Calculate the average face size for the selected faces
        selected_faces = [face for face in bm.faces if face.select]
        if not selected_faces:
            print("No faces selected.")
            return
        total_area = sum(face.calc_area() for face in selected_faces)
        average_area = total_area / len(selected_faces)
        inset_amount = (average_area ** 0.5) * (percentage / 100)
        # Inset all selected faces together
        bmesh.ops.inset_region(bm, faces=selected_faces, thickness=inset_amount, depth=0, use_boundary=True)
        # Update the mesh with the new data
        bmesh.update_edit_mesh(me)
    # Ensure you are in Edit Mode
    if bpy.context.mode == 'EDIT_MESH':
        inset_percentage = InsetValue 
        obj = bpy.context.object
        inset_faces_by_percentage(obj, inset_percentage)

def extrude_three_times(Depth, Ratio_1st_Level, Ratio_2nd_Level, Ratio_3rd_Level):

    def extrude_faces_with_scaled_shrink_fatten(obj, target_distance, extrusion_ratios):
        total_ratio = sum(extrusion_ratios)
        scale_factor = target_distance / total_ratio
        extrusion_distances = [ratio * scale_factor for ratio in extrusion_ratios]
        # Switch to Edit mode
        bpy.ops.object.mode_set(mode='EDIT')
        # Get the BMesh representation
        mesh = bmesh.from_edit_mesh(obj.data)
        # Ensure all normals are up to date
        mesh.normal_update()
        for distance in extrusion_distances:
            # Perform the extrusion with shrink/fatten
            bpy.ops.mesh.extrude_region_shrink_fatten(TRANSFORM_OT_shrink_fatten={"value": -distance})
            bpy.ops.mesh.looptools_circle()
        # Update the mesh to reflect changes
        bmesh.update_edit_mesh(obj.data)
    # Main Execution
    # Make sure an object is selected and in the right mode
    obj = bpy.context.active_object
    if obj and obj.type == 'MESH':
        # Set the target distance for the sum of all extrusions
        target_distance = Depth  # Adjust this to your desired total distance (as a float value)
        # Set the extrusion ratios using float values
        extrusion_ratio1 = Ratio_1st_Level  # First level extrusion ratio
        extrusion_ratio2 = Ratio_2nd_Level # Second level extrusion ratio
        extrusion_ratio3 = Ratio_3rd_Level # Third level extrusion ratio
        # Combine these ratios into a tuple
        extrusion_ratios = (extrusion_ratio1, extrusion_ratio2, extrusion_ratio3)
        # Call the function with the specified target distance and extrusion ratios
        extrude_faces_with_scaled_shrink_fatten(obj, target_distance, extrusion_ratios)
    else:
        print("Please select a mesh object.")

def extrude_three_times_02(Depth, Ratio_1st_Level, Ratio_2nd_Level, Ratio_3rd_Level):

    def extrude_faces_with_scaled_extrusion(obj, target_distance, extrusion_ratios):
        total_ratio = sum(extrusion_ratios)    
        scale_factor = target_distance / total_ratio    
        extrusion_distances = [ratio * scale_factor for ratio in extrusion_ratios]
        # Switch to Edit mode
        bpy.ops.object.mode_set(mode='EDIT')
        # Get the BMesh representation
        mesh = bmesh.from_edit_mesh(obj.data)
        # Ensure all normals are up to date
        mesh.normal_update()
        # Update the mesh in Blender
        bmesh.update_edit_mesh(obj.data)
        # For each extrusion distance, extrude along normals
        for distance in extrusion_distances:
            # Perform the extrusion along normals
            bpy.ops.mesh.extrude_region_move(
                MESH_OT_extrude_region={"use_normal_flip":False, "use_dissolve_ortho_edges":False},
                TRANSFORM_OT_translate={"value":(0,0, -distance), "orient_type":'NORMAL'}
            )
            # Optional: Turn new geometry into a circle using LoopTools (if desired)
            bpy.ops.mesh.looptools_circle()
        # Update the mesh to reflect changes
        bmesh.update_edit_mesh(obj.data)
    # Main Execution
    # Make sure an object is selected and in the right mode
    obj = bpy.context.active_object
    if obj and obj.type == 'MESH':
        # Set the target distance for the sum of all extrusions
        target_distance = Depth  # Adjust this to your desired total distance (float)
        # Set the extrusion ratios using float values
        extrusion_ratio1 = Ratio_1st_Level  # First level extrusion ratio
        extrusion_ratio2 = Ratio_2nd_Level  # Second level extrusion ratio
        extrusion_ratio3 = Ratio_3rd_Level  # Third level extrusion ratio
        # Combine these ratios into a tuple
        extrusion_ratios = (extrusion_ratio1, extrusion_ratio2, extrusion_ratio3)
        # Call the function with the specified target distance and extrusion ratios
        extrude_faces_with_scaled_extrusion(obj, target_distance, extrusion_ratios)
    else:
        print("Please select a mesh object.")

def inset_octagonal_core(InsetValue, Depth, Extrusion1, Extrusion2, Extrusion3, InsetValue2, EdgeSlide, Extrude_Using_Normals):
    select_margin_edges()
    edge_slide(map_range(EdgeSlide, 0.0, 1.0, -1.0, 1.0))
    edge_length = loop_tools_circle()
    if edge_length is None:
        raise RuntimeError("LoopTools Circle failed: the selection must be a closed loop (and the LoopTools add-on must be enabled)")
    output_0_498ea = store_edges_indices()
    bpy.ops.mesh.loop_to_region('INVOKE_DEFAULT', )
    inset(InsetValue)
    select_edges_from_indices(output_0_498ea)
    bpy.ops.mesh.loop_to_region('INVOKE_DEFAULT', )
    bpy.ops.mesh.select_less('INVOKE_DEFAULT', )
    loop_tools_circle()  # make the inner ring round too
    if Extrude_Using_Normals:
        extrude_three_times(float(edge_length * Depth), Extrusion1, Extrusion2, Extrusion3)
    else:
        extrude_three_times_02(float(edge_length * Depth), Extrusion1, Extrusion2, Extrusion3)
    inset(InsetValue2)

# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

def main():
    obj = bpy.context.active_object
    if obj is None or obj.type != 'MESH' or bpy.context.mode != 'EDIT_MESH':
        raise RuntimeError("Select a mesh in Edit Mode with the vertices to inset")
    bevel_vertex_octagonal(SIZE)
    select_vertices_connected_edges()
    select_edges_adjacent_faces()
    inset_octagonal_core(FIRST_INSET, DEPTH, EXTRUSION_1, EXTRUSION_2, EXTRUSION_3, SECOND_INSET,
                         map_range(EDGE_SLIDE, -1.0, 1.0, 0.0, 1.0), EXTRUDE_USING_NORMALS)


if __name__ == "__main__":
    main()
