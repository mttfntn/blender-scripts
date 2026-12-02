# SPDX-License-Identifier: GPL-3.0-or-later
"""Select Vertices Connected Edges - MFTK tool.

Selects every edge connected to the selected vertices (Edit Mode).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bmesh
import bpy

# ===========================================================================
# SETTINGS - none: this script has no adjustable values,
# it works on the current selection.
# ===========================================================================


def select_vertices_connected_edges() -> tuple[bool, str]:
    """Select the edges touching the selected vertices, then switch to Edge mode. Returns (success, message)."""
    obj = bpy.context.object
    if obj is None or obj.type != 'MESH':
        success, message = False, "Select a mesh object"
        return success, message
    set_select_mode('Vertex')

    bm = bmesh.from_edit_mesh(obj.data)
    original_vertices = {v for v in bm.verts if v.select}
    if not original_vertices:
        success, message = False, "Select one or more vertices first"
        return success, message

    count = 0
    for edge in bm.edges:
        touches = edge.verts[0] in original_vertices or edge.verts[1] in original_vertices
        edge.select = touches
        count += touches
    bmesh.update_edit_mesh(obj.data)

    set_select_mode('Edge')
    success, message = True, f"Selected {count} edges"
    return success, message


def set_select_mode(select_mode):
    """Enter Edit Mode (if needed) with 'Vertex', 'Edge' or 'Face' select mode."""
    if bpy.context.object.mode != 'EDIT':
        bpy.ops.object.mode_set(mode='EDIT')
    bpy.context.tool_settings.mesh_select_mode = {
        'Vertex': (True, False, False),
        'Edge': (False, True, False),
        'Face': (False, False, True),
    }[select_mode]


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*select_vertices_connected_edges())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
