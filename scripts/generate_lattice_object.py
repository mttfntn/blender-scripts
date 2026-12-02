# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate Lattice (Object Mode) - MFTK tool.

Wraps the selected objects in a lattice.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy
from mathutils import Vector
import mathutils

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
GRID_SIZE = (4, 4, 4)          # Lattice resolution (X, Y, Z). Each value: 2 - 50 | Default: (4, 4, 4)
INTERPOLATION = 'KEY_LINEAR'   # Options: 'KEY_LINEAR', 'KEY_CARDINAL', 'KEY_CATMULL_ROM', 'KEY_BSPLINE' | Default: 'KEY_LINEAR'
LATTICE_NAME = "MFTK_Lattice"  # Base name; _01, _02... is added. Any text | Default: "MFTK_Lattice"
FLAT_THICKNESS = 0.1           # Minimum lattice thickness for flat selections, as a fraction of the
                               # largest side (keeps it deformable). Range: 0.01 - 1.0 | Default: 0.1
# ===========================================================================

def create_unique_lattice(base_name=LATTICE_NAME, grid_size=(4, 4, 4)):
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


def calculate_exact_bounding_box(objects):
    """
    Calculate the combined bounding box of selected objects in world coordinates.
    """
    if not objects:
        return None, None

    min_corner = [float('inf')] * 3
    max_corner = [float('-inf')] * 3

    for obj in objects:
        for corner in obj.bound_box:
            world_corner = obj.matrix_world @ mathutils.Vector(corner)
            for i in range(3):
                min_corner[i] = min(min_corner[i], world_corner[i])
                max_corner[i] = max(max_corner[i], world_corner[i])

    return min_corner, max_corner


def setup_lattice_dimensions(lattice_obj, min_corner, max_corner):
    """
    Set the lattice dimensions to match the bounding box of selected objects.
    """
    # Calculate center and size of the bounding box
    center = [(min_c + max_c) * 0.5 for min_c, max_c in zip(min_corner, max_corner)]
    dimensions = with_min_thickness([(max_c - min_c) for min_c, max_c in zip(min_corner, max_corner)])

    # Set lattice position and dimensions
    lattice_obj.location = center
    lattice_obj.data.interpolation_type_u = INTERPOLATION
    lattice_obj.data.interpolation_type_v = INTERPOLATION
    lattice_obj.data.interpolation_type_w = INTERPOLATION

    # Adjust the scale to match the exact bounding box dimensions
    lattice_obj.scale = dimensions


def add_unique_lattice_modifier(lattice_obj, objects, lattice_index):
    """
    Add a unique lattice modifier to all objects, referencing the created lattice.
    """
    for obj in objects:
        if obj.type in {'MESH', 'CURVE', 'SURFACE', 'META', 'FONT'}:
            modifier_name = f"MFTK_LatticeModifier_{lattice_index:02d}"
            if not any(mod.name == modifier_name for mod in obj.modifiers):
                mod = obj.modifiers.new(name=modifier_name, type='LATTICE')
                mod.object = lattice_obj


def generate_lattice_object(grid_size: Vector = (4, 4, 4)) -> tuple[bool, str]:
    """Wrap the selected objects in a lattice. Returns (success, message)."""
    grid_size = tuple(int(round(v)) for v in grid_size)
    if bpy.context.mode != 'OBJECT':
        success, message = False, "Switch to Object Mode and select the objects"
        return success, message

    # Object Mode: Create lattice and fit to selected objects
    selected_objects = bpy.context.selected_objects
    if selected_objects:
        min_corner, max_corner = calculate_exact_bounding_box(selected_objects)
        if min_corner and max_corner:
            # Create a unique lattice
            lattice, lattice_name = create_unique_lattice(grid_size=grid_size)

            # Extract the lattice index from its name
            lattice_index = int(lattice_name.split('_')[-1])

            # Setup lattice dimensions
            setup_lattice_dimensions(lattice, min_corner, max_corner)

            # Add unique lattice modifiers to the selected objects
            add_unique_lattice_modifier(lattice, selected_objects, lattice_index)

            # Ensure the lattice is selected at the end
            bpy.context.view_layer.objects.active = lattice
            for obj in bpy.context.scene.objects:
                obj.select_set(obj == lattice)

            success, message = True, f"Created '{lattice_name}' ({grid_size[0]}x{grid_size[1]}x{grid_size[2]})"
        else:
            success, message = False, "Could not measure the selected objects"
    else:
        success, message = False, "Select one or more objects first"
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
    show_result(*generate_lattice_object(GRID_SIZE))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
