# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate Lattice (Edit Mode) - MFTK tool.

Wraps the selected vertices in a lattice.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy
from mathutils import Vector
import bmesh

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
GRID_SIZE = (4, 4, 4)          # Lattice resolution (X, Y, Z). Each value: 2 - 50 | Default: (4, 4, 4)
LATTICE_PADDING = 2.0          # Lattice size relative to the selected vertices. Range: 1.0 - 10.0 | Default: 2.0
LATTICE_NAME = "MFTK_Lattice"  # Base name; _01, _02... is added. Any text | Default: "MFTK_Lattice"
FLAT_THICKNESS = 0.1           # Minimum lattice thickness for flat selections, as a fraction of the
                               # largest side (keeps it deformable). Range: 0.01 - 1.0 | Default: 0.1
# ===========================================================================

def calculate_extreme_vertices(objects):
    """
    Calculate the extreme vertex positions (min and max) on all axes across multiple objects.
    """
    extreme_min = [float('inf')] * 3
    extreme_max = [float('-inf')] * 3
    has_selected_vertices = False

    for obj in objects:
        # Ensure the object is in Edit Mode to access its selected vertices
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode='EDIT')
        bm = bmesh.from_edit_mesh(obj.data)

        # Find selected vertices
        selected_verts = [v for v in bm.verts if v.select]
        if selected_verts:
            has_selected_vertices = True

        # Check vertex positions for extremes
        for v in selected_verts:
            world_coord = obj.matrix_world @ v.co
            for i in range(3):  # Compare X, Y, Z
                extreme_min[i] = min(extreme_min[i], world_coord[i])
                extreme_max[i] = max(extreme_max[i], world_coord[i])

        # Update BMesh and return to Object Mode
        bmesh.update_edit_mesh(obj.data, loop_triangles=False, destructive=False)
        bpy.ops.object.mode_set(mode='OBJECT')

    if has_selected_vertices:
        return extreme_min, extreme_max
    else:
        return None, None


def create_unique_lattice(base_name=LATTICE_NAME, grid_size=(3, 3, 3)):
    """
    Create a unique lattice object with a unique name, setting its resolution.
    """
    # Find a unique name for the lattice
    index = 1
    name = f"{base_name}_{index:02d}"
    while bpy.data.objects.get(name):
        index += 1
        name = f"{base_name}_{index:02d}"

    # Create a new lattice
    lattice_data = bpy.data.lattices.new(name)
    lattice_obj = bpy.data.objects.new(name, lattice_data)
    bpy.context.scene.collection.objects.link(lattice_obj)

    # Set lattice resolution using the provided XYZ vector
    lattice_data.points_u, lattice_data.points_v, lattice_data.points_w = grid_size

    return lattice_obj, name


def setup_lattice(lattice_obj, min_corner, max_corner, scale_factor=2.0):
    """
    Adjust the lattice to cover the bounding box defined by extreme vertex positions.
    Applies an additional scale factor to expand the lattice.
    """
    # Calculate center and dimensions of the bounding box
    center = [(min_c + max_c) * 0.5 for min_c, max_c in zip(min_corner, max_corner)]
    dimensions = with_min_thickness([(max_c - min_c) for min_c, max_c in zip(min_corner, max_corner)])

    # Apply the scale factor to the dimensions
    scaled_dimensions = [dim * scale_factor for dim in dimensions]

    # Set the lattice's location and scale
    lattice_obj.location = center
    lattice_obj.scale = [dim * 0.5 for dim in scaled_dimensions]



def create_vertex_group(obj, group_name):
    """
    Create a vertex group for the selected vertices in the given object.
    """
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bm = bmesh.from_edit_mesh(obj.data)

    selected_verts = [v for v in bm.verts if v.select]
    if not selected_verts:
        print(f"No vertices selected in {obj.name}. Skipping vertex group creation.")
        bpy.ops.object.mode_set(mode='OBJECT')
        return None

    vertex_indices = [v.index for v in selected_verts]

    # Update the BMesh and switch back to Object Mode
    bmesh.update_edit_mesh(obj.data, loop_triangles=False, destructive=False)
    bpy.ops.object.mode_set(mode='OBJECT')

    # Create the vertex group and assign vertices
    vg = obj.vertex_groups.new(name=group_name)
    vg.add(vertex_indices, weight=1.0, type='REPLACE')

    return group_name


def assign_lattice_modifier(obj, lattice_obj, lattice_index, vertex_group_name=None):
    """
    Add a lattice modifier to the object, referencing the created lattice, with a unique name.
    """
    modifier_name = f"MFTK_LatticeModifier_{lattice_index:02d}"
    lattice_mod = obj.modifiers.new(name=modifier_name, type='LATTICE')
    lattice_mod.object = lattice_obj
    if vertex_group_name:
        lattice_mod.vertex_group = vertex_group_name


def generate_lattice_edit(grid_size: Vector = (4, 4, 4)) -> tuple[bool, str]:
    """Wrap the selected vertices of the selected meshes in a lattice. Returns (success, message)."""
    grid_size = tuple(int(round(v)) for v in grid_size)
    if bpy.context.mode != 'EDIT_MESH':
        success, message = False, "Select vertices of a mesh in Edit Mode"
        return success, message

    # Get all selected objects
    selected_objects = bpy.context.selected_objects
    object_names = [obj.name for obj in selected_objects]

    # Calculate the extreme vertex positions for all selected vertices
    extreme_min, extreme_max = calculate_extreme_vertices(selected_objects)

    if extreme_min and extreme_max:
        # Create a unique lattice
        lattice, lattice_name = create_unique_lattice(grid_size=grid_size)

        # Setup lattice with additional scaling factor
        setup_lattice(lattice, extreme_min, extreme_max, scale_factor=LATTICE_PADDING)

        # Process each object
        for obj_name in object_names:
            obj = bpy.data.objects.get(obj_name)
            if obj and obj.type == 'MESH':
                # Generate a unique vertex group name
                group_index = len(obj.vertex_groups)
                group_name = f"MFTK_LatticeGenerator_{obj.name}_{group_index:02d}"

                # Create a vertex group for the selected vertices
                create_vertex_group(obj, group_name)

                # Assign a unique lattice modifier to the object
                lattice_index = int(lattice_name.split('_')[-1])  # Extract lattice index
                assign_lattice_modifier(obj, lattice, lattice_index, group_name)

        # Ensure the lattice is selected at the end
        bpy.context.view_layer.objects.active = lattice
        for obj in bpy.context.scene.objects:
            obj.select_set(obj == lattice)

        success, message = True, f"Created '{lattice_name}' ({grid_size[0]}x{grid_size[1]}x{grid_size[2]})"
    else:
        success, message = False, "Select one or more vertices first"
    return success, message

def with_min_thickness(dimensions):
    """Give flat (zero-size) sides a thickness, so the lattice can still deform them."""
    largest = max(dimensions)
    minimum = largest * FLAT_THICKNESS if largest > 0 else 1.0
    return [max(d, minimum) for d in dimensions]


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*generate_lattice_edit(GRID_SIZE))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
