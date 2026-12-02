# SPDX-License-Identifier: GPL-3.0-or-later
"""Select Margin Edges - MFTK tool.

Selects the border edges of the selected faces (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def select_margin_edges() -> tuple[bool, str]:
    """Keep only the edges that border the selected faces. Returns (success, message)."""
    obj = bpy.context.object
    if obj is None or obj.type != 'MESH':
        success, message = False, "Select a mesh object"
        return success, message
    if obj.mode != 'EDIT':
        bpy.ops.object.mode_set(mode='EDIT')

    me = obj.data
    bm = bmesh.from_edit_mesh(me)

    margin = [edge for edge in bm.edges if sum(1 for f in edge.link_faces if f.select) == 1]
    if not margin:
        success, message = False, "Select one or more faces first"
        return success, message

    for edge in bm.edges:
        edge.select = False
    for edge in margin:
        edge.select = True

    bmesh.update_edit_mesh(me)
    bpy.ops.mesh.select_mode(type='EDGE')
    success, message = True, f"Selected {len(margin)} margin edges"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*select_margin_edges())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
