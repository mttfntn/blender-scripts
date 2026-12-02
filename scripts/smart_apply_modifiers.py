# SPDX-License-Identifier: GPL-3.0-or-later
"""Smart Apply Modifiers - MFTK tool.

Applies the modifiers of the selected objects, except the ones listed in the settings.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
SKIP_MODIFIER_TYPES = {'BEVEL', 'WEIGHTED_NORMAL', 'SUBSURF'}   # Modifier types that are NOT applied.
                       # Any Blender modifier types, e.g. 'MIRROR', 'ARRAY', 'SOLIDIFY'
                       # Default: {'BEVEL', 'WEIGHTED_NORMAL', 'SUBSURF'}
SKIP_NODE_GROUPS = {"Smooth by Angle"}   # Geometry Nodes modifiers (by node group name) that are NOT applied.
                       # Default: {"Smooth by Angle"}
# ===========================================================================

# Object types that can have modifiers applied
_APPLICABLE = {'MESH', 'CURVE', 'SURFACE', 'META', 'FONT'}


def smart_apply_modifiers() -> tuple[bool, str]:
    """Apply the modifiers of each selected object, keeping the ones in the skip lists. Returns (success, message)."""
    selected_objs = bpy.context.selected_objects
    if not selected_objs:
        success, message = False, "Select one or more objects first"
        return success, message
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    applied, skipped, failed = 0, 0, []
    for obj in selected_objs:
        if obj.type not in _APPLICABLE:
            continue
        with bpy.context.temp_override(object=obj, active_object=obj):
            for mod in list(obj.modifiers):  # copy: the stack shrinks as we apply
                is_skipped_node_group = mod.type == 'NODES' and mod.node_group and mod.node_group.name in SKIP_NODE_GROUPS
                if mod.type in SKIP_MODIFIER_TYPES or is_skipped_node_group:
                    skipped += 1
                    continue
                try:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                    applied += 1
                except RuntimeError as e:
                    failed.append(f"{obj.name}/{mod.name}")
                    print(f"Could not apply '{mod.name}' on '{obj.name}': {e}")

    summary = f"Applied {applied} modifiers, kept {skipped}"
    if failed:
        success, message = False, f"{summary}, {len(failed)} failed: {', '.join(failed[:3])}{'...' if len(failed) > 3 else ''}"
    else:
        success, message = True, summary
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*smart_apply_modifiers())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
