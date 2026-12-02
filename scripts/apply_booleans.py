# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply Booleans - MFTK tool.

Adds live boolean modifiers to the active object, using the other selected objects as cutters.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
BOOL_OPERATION = 'DIFFERENCE'   # Options: 'DIFFERENCE', 'UNION', 'INTERSECT' | Default: 'DIFFERENCE'
BOOL_SOLVER = 'EXACT'           # Options: 'EXACT', 'FLOAT' (fast), 'MANIFOLD' | Default: 'EXACT'
CUTTER_COLLECTION = "BOOLEANS"  # Collection the cutters are moved into. Any text | Default: "BOOLEANS"
CUTTER_DISPLAY = 'WIRE'         # How cutters are shown. Options: 'BOUNDS', 'WIRE', 'SOLID', 'TEXTURED' | Default: 'WIRE'
# ===========================================================================


def apply_booleans(operation: str = "DIFFERENCE", solver: str = "EXACT") -> tuple[bool, str]:
    """Add a boolean modifier on the active object for each other selected mesh, and move
    those cutters into CUTTER_COLLECTION. Returns (success, message)."""
    solver = {'FAST': 'FLOAT'}.get(solver, solver)   # Blender 5.x renamed FAST to FLOAT
    active_obj = bpy.context.active_object
    if active_obj is None:
        success, message = False, "There is no active object"
        return success, message
    cutters = [obj for obj in bpy.context.selected_objects if obj != active_obj and obj.type == 'MESH']
    if not cutters:
        success, message = False, "Select the cutters, then the base object last (active)"
        return success, message

    # The cutter collection, in this scene
    scene = bpy.context.scene
    bool_col = next((c for c in scene.collection.children_recursive if c.name == CUTTER_COLLECTION), None)
    if bool_col is None:
        bool_col = bpy.data.collections.get(CUTTER_COLLECTION)
        if bool_col is None or bool_col.objects or bool_col.children:
            bool_col = bpy.data.collections.new(CUTTER_COLLECTION)
        scene.collection.children.link(bool_col)

    for obj in cutters:
        # Replace an existing boolean that uses this cutter
        for mod in [m for m in active_obj.modifiers if m.type == 'BOOLEAN' and m.object == obj]:
            active_obj.modifiers.remove(mod)

        bool_mod = active_obj.modifiers.new(name=f"Bool_{operation.title()}_{obj.name}", type='BOOLEAN')
        bool_mod.operation = operation
        bool_mod.solver = solver
        bool_mod.object = obj

        # Move the cutter into the cutter collection
        if obj.name not in bool_col.objects:
            bool_col.objects.link(obj)
        for col in list(obj.users_collection):
            if col != bool_col:
                col.objects.unlink(obj)
        obj.display_type = CUTTER_DISPLAY

    success, message = True, f"{operation.title()} booleans from {len(cutters)} cutters ({solver.title()} solver)"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*apply_booleans(BOOL_OPERATION, BOOL_SOLVER))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
