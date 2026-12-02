# SPDX-License-Identifier: GPL-3.0-or-later
"""Fix Circle Rotation - MFTK tool.

Rotates a circle mesh by half a segment, so its flat sides line up with the
X and Y axes, and fits it to TARGET_SIZE (Object Mode, active object).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import math

import bpy
from mathutils import Matrix

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
TARGET_SIZE = 2.0    # X and Y size of the circle after the fix (scene units). Range: > 0 | Default: 2.0
# ===========================================================================


def fix_circle_rotation() -> tuple[bool, str]:
    """Rotate the active circle mesh by half a segment and resize it. Returns (success, message)."""
    obj = bpy.context.active_object
    if obj is None or obj.type != 'MESH':
        success, message = False, "Select a circle mesh object"
        return success, message
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    me = obj.data
    if not me.vertices:
        success, message = False, f"'{obj.name}' has no vertices"
        return success, message

    # Segments = vertices on the rim (a filled circle can have an extra center vertex)
    face_count = {}
    for poly in me.polygons:
        for key in poly.edge_keys:
            face_count[key] = face_count.get(key, 0) + 1
    rim = {i for e in me.edges if face_count.get(e.key, 0) < 2 for i in e.vertices}
    segments = len(rim) or len(me.vertices)

    # 1. Rotate the mesh by half a segment around its local Z axis
    me.transform(Matrix.Rotation(math.radians(360.0 / segments / 2.0), 4, 'Z'))

    # 2. Scale the mesh so its world size becomes TARGET_SIZE on X and Y
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    width = (max(xs) - min(xs)) * abs(obj.scale.x)
    height = (max(ys) - min(ys)) * abs(obj.scale.y)
    scale_x = TARGET_SIZE / width if width else 1.0
    scale_y = TARGET_SIZE / height if height else 1.0
    me.transform(Matrix.Diagonal((scale_x, scale_y, 1.0, 1.0)))
    me.update()

    success, message = True, f"Rotated {segments}-segment circle and sized it to {TARGET_SIZE:g}"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*fix_circle_rotation())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
