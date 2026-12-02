# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply Shading - MFTK tool.

Sets Flat, Smooth or Auto Smooth on the selected objects and their boolean cutters.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import math

import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
SHADE_MODE = 'SMOOTH'        # Options: 'FLAT', 'SMOOTH', 'AUTO_SMOOTH' | Default: 'SMOOTH'
AUTO_SMOOTH_ANGLE = 30.0     # Degrees, only used by AUTO_SMOOTH. Range: 0.0 - 180.0 | Default: 30.0
# ===========================================================================

_SMOOTH_BY_ANGLE = "Smooth by Angle"   # node group Blender's Auto Smooth uses


def apply_shading(shade_mode: str = "AUTO_SMOOTH") -> tuple[bool, str]:
    """Shade the selected meshes and the cutters of their boolean modifiers.
    `shade_mode`: 'FLAT', 'SMOOTH' or 'AUTO_SMOOTH'. Returns (success, message)."""
    selected_objs = list(bpy.context.selected_objects)
    active_obj = bpy.context.active_object
    if not selected_objs:
        success, message = False, "Select one or more objects first"
        return success, message
    if shade_mode not in {'FLAT', 'SMOOTH', 'AUTO_SMOOTH'}:
        success, message = False, f"Unknown shading mode '{shade_mode}'"
        return success, message
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    # 1. The meshes to shade: the selected ones and their boolean cutters
    main_shapes = {obj for obj in selected_objs if obj.type == 'MESH'}
    cutter_shapes = {mod.object for obj in main_shapes for mod in obj.modifiers
                     if mod.type == 'BOOLEAN' and mod.object and mod.object.type == 'MESH'} - main_shapes
    targets = main_shapes | cutter_shapes
    if not targets:
        success, message = False, "Select one or more mesh objects"
        return success, message

    # 2. Shade them all in one go
    bpy.ops.object.select_all(action='DESELECT')
    for obj in targets:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(targets))

    if shade_mode == 'AUTO_SMOOTH':
        # Blender's own Auto Smooth: smooth shading + a "Smooth by Angle" modifier (reused if present)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(AUTO_SMOOTH_ANGLE))
    else:
        if shade_mode == 'FLAT':
            bpy.ops.object.shade_flat()
        else:
            bpy.ops.object.shade_smooth()
        # Remove Auto Smooth modifiers left from before (collect first, then remove)
        for obj in targets:
            old = [mod for mod in obj.modifiers
                   if mod.type == 'NODES' and mod.node_group and mod.node_group.name.startswith(_SMOOTH_BY_ANGLE)]
            for mod in old:
                obj.modifiers.remove(mod)

    # 3. Restore the user's selection
    bpy.ops.object.select_all(action='DESELECT')
    for obj in selected_objs:
        obj.select_set(True)
    if active_obj:
        bpy.context.view_layer.objects.active = active_obj

    label = {'FLAT': "Flat", 'SMOOTH': "Smooth", 'AUTO_SMOOTH': "Auto Smooth"}[shade_mode]
    success, message = True, f"{label} on {len(main_shapes)} objects and {len(cutter_shapes)} cutters"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*apply_shading(SHADE_MODE))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
