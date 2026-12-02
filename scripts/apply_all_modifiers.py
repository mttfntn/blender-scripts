# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply All Modifiers - MFTK tool.

Applies every modifier of the selected objects.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================

# Object types that can have modifiers applied
_APPLICABLE = {'MESH', 'CURVE', 'SURFACE', 'META', 'FONT'}


def apply_all_modifiers() -> tuple[bool, str]:
    """Apply the whole modifier stack of each selected object. Returns (success, message)."""
    selected_objs = bpy.context.selected_objects
    if not selected_objs:
        success, message = False, "Select one or more objects first"
        return success, message
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')

    applied, failed = 0, []
    for obj in selected_objs:
        if obj.type not in _APPLICABLE:
            continue
        # Apply on this object without changing the selection or the active object
        with bpy.context.temp_override(object=obj, active_object=obj):
            for mod in list(obj.modifiers):  # copy: the stack shrinks as we apply
                try:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                    applied += 1
                except RuntimeError as e:
                    # e.g. a mesh with shape keys, or a mesh shared by several objects
                    failed.append(f"{obj.name}/{mod.name}")
                    print(f"Could not apply '{mod.name}' on '{obj.name}': {e}")

    if failed:
        success, message = False, f"Applied {applied} modifiers, {len(failed)} failed: {', '.join(failed[:3])}{'...' if len(failed) > 3 else ''}"
    else:
        success, message = True, f"Applied {applied} modifiers"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*apply_all_modifiers())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
