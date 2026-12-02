# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply Mirror - MFTK tool.

Shows a clickable gizmo to add a mirror modifier on an axis (needs a 3D Viewport).
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import blf
import bpy
import gpu
import math
from bpy_extras.view3d_utils import location_3d_to_region_2d
from gpu_extras.batch import batch_for_shader
from mathutils import Vector

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
BUTTON_RADIUS = 15           # Size of the clickable axis buttons, in pixels. Range: 5 - 50 | Default: 15
GIZMO_SIZE = 1.25            # Length of the outer axes, relative to half the object size. Range: 0.5 - 5.0 | Default: 1.25
INNER_GIZMO_RATIO = 0.5      # Inner (empty) axes length, relative to the outer ones. Range: 0.1 - 0.9 | Default: 0.5
EMPTY_COLLECTION = "EMPTIES" # Collection for the mirror empties. Any text | Default: "EMPTIES"
MIRROR_CLIPPING = True       # Mirror modifier "Clipping". True / False | Default: True
MIRROR_MERGE = True          # Mirror modifier "Merge". True / False | Default: True

# Run from the Text Editor, the gizmo opens in the first 3D Viewport of the window.
# ===========================================================================


def apply_mirror() -> tuple[bool, str]:
    """Start the clickable mirror gizmo in the 3D Viewport. Returns (success, message)."""
    class VIEW3D_OT_clickable_mirror_gizmo(bpy.types.Operator):
        """Auto-detects Single vs Multi-Object selection for advanced mirror pivoting."""
        bl_idname = "view3d.clickable_mirror_gizmo"
        bl_label = "Dynamic Standalone Mirror Gizmo"
        bl_options = {'REGISTER', 'UNDO'}

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._handle_3d = None
            self._handle_2d = None
            self.shader = gpu.shader.from_builtin('UNIFORM_COLOR')
            self.mouse_pos = Vector((0, 0))
            self.hovered_axis = None  
            self.button_positions_2d = {}  
            self.outer_gizmo_size = 2.0
            self.inner_gizmo_size = 1.0
            # New variables to handle multi-object logic
            self.is_multi_mode = False
            self.pivot_obj = None
            self.target_objs = []
            self.gizmo_origin = Vector((0, 0, 0))

        def calculate_dynamic_sizes(self, obj):
            if not obj or obj.type != 'MESH':
                return
            dims = obj.dimensions
            max_dim = max(dims.x, dims.y, dims.z)
            if max_dim < 0.001:
                max_dim = 2.0
            self.outer_gizmo_size = (max_dim * 0.5) * GIZMO_SIZE
            self.inner_gizmo_size = self.outer_gizmo_size * INNER_GIZMO_RATIO

        def modal(self, context, event):
            context.area.tag_redraw()
            # Navigation pass-through
            if event.type in {'MIDDLEMOUSE', 'WHEELUPMOUSE', 'WHEELDOWNMOUSE', 'MOUSEROTATE', 'TRACKPADPAN', 'TRACKPADZOOM'}:
                return {'PASS_THROUGH'}
            # Hover logic
            if event.type == 'MOUSEMOVE':
                self.mouse_pos = Vector((event.mouse_region_x, event.mouse_region_y))
                self.hovered_axis = None
                for handle_key, pos_2d in self.button_positions_2d.items():
                    if pos_2d and (self.mouse_pos - pos_2d).length <= BUTTON_RADIUS:
                        self.hovered_axis = handle_key
                        break
            # Click logic
            elif event.type == 'LEFTMOUSE':
                if event.value == 'PRESS':
                    if self.hovered_axis:
                        self.apply_mirror(context, self.hovered_axis)
                        self.remove_handlers()
                        return {'FINISHED'}
                    else:
                        self.remove_handlers()
                        self.report({'INFO'}, "Mirror Gizmo dismissed.")
                        return {'CANCELLED'}
            elif event.type in {'ESC', 'RIGHTMOUSE'}:
                self.remove_handlers()
                self.report({'INFO'}, "Mirror Gizmo Cancelled.")
                return {'CANCELLED'}
            return {'RUNNING_MODAL'}

        def invoke(self, context, event):
            if context.space_data.type != 'VIEW_3D':
                self.report({'WARNING'}, "Must run inside a 3D Viewport!")
                return {'CANCELLED'}
            active_obj = context.active_object
            selected_objs = context.selected_objects
            if not active_obj or active_obj.type != 'MESH':
                self.report({'WARNING'}, "Please ensure the active object is a mesh.")
                return {'CANCELLED'}
            # --- MULTI-OBJECT WORKFLOW DETECTION ---
            if len(selected_objs) > 1:
                self.is_multi_mode = True
                self.pivot_obj = active_obj
                self.gizmo_origin = active_obj.location
                # The objects receiving the mirror are everything selected EXCEPT the active one
                self.target_objs = [obj for obj in selected_objs if obj != active_obj and obj.type == 'MESH']
                if not self.target_objs:
                    self.report({'WARNING'}, "Select mesh objects to mirror, and the pivot object last (active).")
                    return {'CANCELLED'}
                self.calculate_dynamic_sizes(active_obj)
            else:
                self.is_multi_mode = False
                self.pivot_obj = None
                self.gizmo_origin = active_obj.location
                self.target_objs = [active_obj]
                self.calculate_dynamic_sizes(active_obj)
            self._handle_3d = bpy.types.SpaceView3D.draw_handler_add(
                self.draw_callback_3d, (context,), 'WINDOW', 'POST_VIEW'
            )
            self._handle_2d = bpy.types.SpaceView3D.draw_handler_add(
                self.draw_callback_2d, (context,), 'WINDOW', 'POST_PIXEL'
            )
            context.window_manager.modal_handler_add(self)
            return {'RUNNING_MODAL'}

        def remove_handlers(self):
            if self._handle_3d:
                bpy.types.SpaceView3D.draw_handler_remove(self._handle_3d, 'WINDOW')
            if self._handle_2d:
                bpy.types.SpaceView3D.draw_handler_remove(self._handle_2d, 'WINDOW')

        def apply_mirror(self, context, handle_key):
            axis_label, handle_type = handle_key.split('_')
            axis_map = {
                '+X': (0, False), '-X': (0, True),
                '+Y': (1, False), '-Y': (1, True),
                '+Z': (2, False), '-Z': (2, True)
            }
            axis_idx, do_flip = axis_map[axis_label]
            use_empty = (handle_type == 'inner')
            # Setup Empties collection ONLY if we are in single mode and clicked the inner ring
            empty_col = None
            if not self.is_multi_mode and use_empty:
                scene = context.scene
                empty_col = next((c for c in scene.collection.children_recursive if c.name == EMPTY_COLLECTION), None)
                if empty_col is None:
                    empty_col = bpy.data.collections.new(EMPTY_COLLECTION)
                    scene.collection.children.link(empty_col)
            # Modifier name suffix, by mode
            if self.is_multi_mode:
                suffix = "ActivePivot"
            else:
                suffix = "Empty" if use_empty else "Local"
            for obj in self.target_objs:
                if obj.type == 'MESH':
                    mod_name = f"Mirror_{axis_label}_{suffix}"
                    mod = obj.modifiers.new(name=mod_name, type='MIRROR')
                    mod.use_axis[0] = mod.use_axis[1] = mod.use_axis[2] = False
                    mod.use_bisect_axis[0] = mod.use_bisect_axis[1] = mod.use_bisect_axis[2] = False
                    mod.use_bisect_flip_axis[0] = mod.use_bisect_flip_axis[1] = mod.use_bisect_flip_axis[2] = False
                    mod.use_axis[axis_idx] = True
                    mod.use_bisect_axis[axis_idx] = True
                    mod.use_bisect_flip_axis[axis_idx] = do_flip
                    mod.use_clip = MIRROR_CLIPPING
                    mod.use_mirror_merge = MIRROR_MERGE
                    # Assign the Mirror Object
                    if self.is_multi_mode:
                        mod.mirror_object = self.pivot_obj
                    elif use_empty and empty_col:
                        # Generate the 0,0,0 empty if in single-mode inner click
                        empty = bpy.data.objects.new(name=f"Mirror_Empty_{obj.name}", object_data=None)
                        empty.empty_display_type = 'PLAIN_AXES'
                        empty.location = (0.0, 0.0, 0.0)
                        empty_col.objects.link(empty)
                        mod.mirror_object = empty
            self.report({'INFO'}, f"Applied Mirror {axis_label} ({suffix})!")

        def draw_callback_3d(self, context):
            region = context.region
            rv3d = context.space_data.region_3d
            origin = self.gizmo_origin  # Pivot dynamically based on mode
            outer_axes_3d = {
                '+X_outer': origin + Vector((self.outer_gizmo_size, 0, 0)),
                '-X_outer': origin - Vector((self.outer_gizmo_size, 0, 0)),
                '+Y_outer': origin + Vector((0, self.outer_gizmo_size, 0)),
                '-Y_outer': origin - Vector((0, self.outer_gizmo_size, 0)),
                '+Z_outer': origin + Vector((0, 0, self.outer_gizmo_size)),
                '-Z_outer': origin - Vector((0, 0, self.outer_gizmo_size)),
            }
            inner_axes_3d = {
                '+X_inner': origin + Vector((self.inner_gizmo_size, 0, 0)),
                '-X_inner': origin - Vector((self.inner_gizmo_size, 0, 0)),
                '+Y_inner': origin + Vector((0, self.inner_gizmo_size, 0)),
                '-Y_inner': origin - Vector((0, self.inner_gizmo_size, 0)),
                '+Z_inner': origin + Vector((0, 0, self.inner_gizmo_size)),
                '-Z_inner': origin - Vector((0, 0, self.inner_gizmo_size)),
            }
            for key, pos_3d in {**outer_axes_3d, **inner_axes_3d}.items():
                self.button_positions_2d[key] = location_3d_to_region_2d(region, rv3d, pos_3d)
            colors = {
                'X': (1.0, 0.25, 0.25, 0.85),
                'Y': (0.25, 1.0, 0.25, 0.85),
                'Z': (0.25, 0.55, 1.0, 0.85),
            }
            gpu.state.depth_test_set('NONE')
            gpu.state.line_width_set(3.0)
            self.shader.bind()
            for key, pos_3d in outer_axes_3d.items():
                col_key = key[1]
                line_color = colors[col_key]
                label_base = key.split('_')[0]
                if self.hovered_axis and self.hovered_axis.startswith(label_base):
                    line_color = (line_color[0]+0.2, line_color[1]+0.2, line_color[2]+0.2, 1.0)
                line_batch = batch_for_shader(self.shader, 'LINES', {"pos": [origin, pos_3d]})
                self.shader.uniform_float("color", line_color)
                line_batch.draw(self.shader)
            gpu.state.line_width_set(1.0)

        def draw_callback_2d(self, context):
            colors = {
                'X': (0.9, 0.2, 0.2, 1.0),
                'Y': (0.2, 0.8, 0.2, 1.0),
                'Z': (0.2, 0.45, 0.9, 1.0),
            }
            for key, pos_2d in self.button_positions_2d.items():
                if not pos_2d:
                    continue
                label, handle_type = key.split('_')
                col_key = label[1]
                base_color = colors[col_key]
                is_hovered = (self.hovered_axis == key)
                if is_hovered:
                    draw_color = (base_color[0] + 0.1, base_color[1] + 0.1, base_color[2] + 0.1, 1.0)
                    active_radius = BUTTON_RADIUS + 3
                else:
                    draw_color = base_color
                    active_radius = BUTTON_RADIUS
                if handle_type == 'outer':
                    self.draw_circle(pos_2d.x, pos_2d.y, active_radius, draw_color, fill=True)
                else:
                    self.draw_circle(pos_2d.x, pos_2d.y, active_radius, draw_color, fill=False)
                font_id = 0
                blf.size(font_id, 10 if handle_type == 'inner' else 12)
                blf.color(font_id, 1.0, 1.0, 1.0, 1.0 if handle_type == 'outer' else 0.8)
                blf.position(font_id, pos_2d.x - 7, pos_2d.y - 4, 0)
                blf.draw(font_id, label)
            # HUD Overlay Instructions (Dynamic based on mode)
            cx = context.region.width / 2.0
            cy = context.region.height - 50
            blf.size(font_id, 16)
            if self.is_multi_mode:
                text_shadow = f"MULTI-MODE: Mirroring {len(self.target_objs)} object(s) across Active Object | [ESC] Exit"
            else:
                text_shadow = "MIRROR: Solid Outer = Local Mirror | Hollow Inner = Empty (0,0,0) Mirror | [ESC] Exit"
            blf.color(font_id, 0.0, 0.0, 0.0, 0.8)
            blf.position(font_id, cx - len(text_shadow)*4, cy - 1, 0)
            blf.draw(font_id, text_shadow)
            blf.color(font_id, 1.0, 1.0, 1.0, 1.0)
            blf.position(font_id, cx - len(text_shadow)*4, cy, 0)
            blf.draw(font_id, text_shadow)

        def draw_circle(self, x, y, radius, color, fill=True):
            segments = 32
            if fill:
                coords = [(x, y)]
                indices = []
                for i in range(segments):
                    angle = (math.pi * 2 * i) / segments
                    coords.append((x + math.cos(angle) * radius, y + math.sin(angle) * radius))
                    if i > 0:
                        indices.append((0, i, i + 1))
                indices.append((0, segments, 1))
                batch = batch_for_shader(self.shader, 'TRIS', {"pos": coords}, indices=indices)
            else:
                coords = []
                for i in range(segments):
                    angle = (math.pi * 2 * i) / segments
                    coords.append((x + math.cos(angle) * radius, y + math.sin(angle) * radius))
                line_coords = []
                for i in range(segments):
                    line_coords.append(coords[i])
                    line_coords.append(coords[(i + 1) % segments])
                gpu.state.line_width_set(3.0)
                batch = batch_for_shader(self.shader, 'LINES', {"pos": line_coords})
            self.shader.uniform_float("color", color)
            batch.draw(self.shader)
            gpu.state.line_width_set(1.0)
    # Register the gizmo operator (again, so edits to this file are picked up) and start it
    try:
        bpy.utils.unregister_class(VIEW3D_OT_clickable_mirror_gizmo)
    except RuntimeError:
        pass
    bpy.utils.register_class(VIEW3D_OT_clickable_mirror_gizmo)
    with bpy.context.temp_override(**_view3d_override()):
        result = bpy.ops.view3d.clickable_mirror_gizmo('INVOKE_DEFAULT')
    if 'CANCELLED' in result:
        success, message = False, "Select a mesh (or meshes plus the pivot object, active)"
        return success, message
    success, message = True, "Click an axis in the 3D Viewport to mirror (Esc to cancel)"
    return success, message


def _view3d_override():
    """Nothing if the current area is a 3D Viewport, else the first one (when run from the Text Editor)."""
    if bpy.context.area and bpy.context.area.type == 'VIEW_3D':
        return {}
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            return {'area': area, 'region': next(r for r in area.regions if r.type == 'WINDOW')}
    raise RuntimeError("Apply Mirror needs a 3D Viewport in this window")


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*apply_mirror())


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
