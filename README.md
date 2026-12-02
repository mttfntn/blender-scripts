# blender-scripts

[![Blender](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmttfntn%2Fblender-scripts%2Fmain%2Fmanifest.json&query=%24.blender_version&label=Blender&color=orange&logo=blender&logoColor=white)](manifest.json)
[![Tests](https://github.com/mttfntn/blender-scripts/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/mttfntn/blender-scripts/actions/workflows/tests.yml)
[![License](https://img.shields.io/github/license/mttfntn/blender-scripts)](LICENSE)
[![Language](https://img.shields.io/github/languages/top/mttfntn/blender-scripts)](scripts)

A collection of standalone Python scripts for Blender 5.3. They are not an
add-on: open one in Blender's Text Editor and press **Run Script**. Each
script does its job once and registers nothing (no menu entries, no
operators), so it leaves no trace in Blender's interface. The one exception
is `apply_mirror.py`, which registers a small operator for its clickable
gizmo.

## Scripts

All scripts are in [`scripts/`](scripts). "Use in" says the mode and what to
select before running; settings are explained under [Settings](#settings).

### Modeling (Edit Mode)

| Script | What it does | Use in | Settings |
| --- | --- | --- | --- |
| [`quad_fill.py`](scripts/quad_fill.py) | Fills holes with quads, like Grid Fill, but the sides don't need matching edge counts: straight strips joined by the classic cheat-sheet transitions (3-1, 4-2, 5-3 and 1-2, 2-3, 3-4). An odd edge count gets exactly one triangle. Run again with the new faces selected to cycle the rotation. | Edit Mode, the hole's border edges (Alt+click) | [yes](#quad_fillpy) |
| [`align_vertices_linear.py`](scripts/align_vertices_linear.py) | Lines up the selected vertices on the straight line between the two farthest ones. | Edit Mode, 3+ vertices | none |
| [`align_vertices_curve.py`](scripts/align_vertices_curve.py) | Turns an open line of vertices into a clean arc through its first, middle and last vertex. | Edit Mode, an open line of 3+ vertices that isn't straight | none |
| [`align_vertices_grid.py`](scripts/align_vertices_grid.py) | Straightens a grid of vertices into clean rows and columns, from keeping the original spacing to perfectly equal squares. | Edit Mode, a rectangular patch with no holes | [yes](#align_vertices_gridpy) |
| [`loop_tools_circle_fixed_center.py`](scripts/loop_tools_circle_fixed_center.py) | Makes a closed edge loop a perfect, evenly spaced circle without moving its center (LoopTools is not needed). | Edit Mode, one closed loop | none |
| [`create_cross_edge_loops.py`](scripts/create_cross_edge_loops.py) | Cuts a cross of edge loops through the selected faces and selects the new center vertices (or the faces around them). | Edit Mode, faces | [yes](#create_cross_edge_loopspy) |
| [`extrude_along_edge_flow_linear.py`](scripts/extrude_along_edge_flow_linear.py) | Extrudes the selected edges straight on, following the edges that run into them. | Edit Mode, an edge loop or segment | [yes](#extrude_along_edge_flow_linearpy) |
| [`extrude_along_arc_projection_curved.py`](scripts/extrude_along_arc_projection_curved.py) | Extrudes the selected edges continuing the curvature of the surface. | Edit Mode, an edge loop or segment | [yes](#extrude_along_arc_projection_curvedpy) |
| [`extrude_along_perpendicular_normals.py`](scripts/extrude_along_perpendicular_normals.py) | Extrudes the selected edges along the vertex normals, out of the surface. | Edit Mode, an edge loop or segment | [yes](#extrude_along_perpendicular_normalspy) |
| [`radial_connection_reduction.py`](scripts/radial_connection_reduction.py) | Halves the number of edges running into a loop: dissolves every other vertex and rebuilds the faces as quads. Can extrude the loop first. | Edit Mode, a vertex loop with one active vertex; needs a 3D Viewport | [yes](#radial_connection_reductionpy) |
| [`circular_inset.py`](scripts/circular_inset.py) | Makes a round inset with three extrusions from the selected faces. | Edit Mode, faces; needs the LoopTools add-on | [yes](#circular_insetpy) |
| [`inset_octagonal.py`](scripts/inset_octagonal.py) | Makes the classic octagonal inset with three extrusions around the selected vertices. | Edit Mode, vertices; needs the LoopTools add-on | [yes](#inset_octagonalpy) |
| [`origin_to_selection.py`](scripts/origin_to_selection.py) | Moves the active object's origin to the selection, keeping the 3D cursor, the object selection and Edit Mode as they were. | Edit Mode, vertices; needs a 3D Viewport | none |

### Selection

| Script | What it does | Use in | Settings |
| --- | --- | --- | --- |
| [`select_margin_edges.py`](scripts/select_margin_edges.py) | Selects the border edges of the selected faces. | Edit Mode, faces | none |
| [`select_edges_adjacent_faces.py`](scripts/select_edges_adjacent_faces.py) | Selects the faces on both sides of the selected edges. | Edit Mode, edges | [yes](#select_edges_adjacent_facespy) |
| [`select_vertices_connected_edges.py`](scripts/select_vertices_connected_edges.py) | Selects every edge touching the selected vertices, then switches to Edge select. | Edit Mode, vertices | none |
| [`select_cross_faces_edge_rings.py`](scripts/select_cross_faces_edge_rings.py) | Selects the edge rings crossing the selected faces in both directions. | Edit Mode, faces | none |
| [`switch_to_edit_mode.py`](scripts/switch_to_edit_mode.py) | Enters Edit Mode with Vertex, Edge or Face select. | an active mesh | [yes](#switch_to_edit_modepy) |
| [`select_hierarchy.py`](scripts/select_hierarchy.py) | Adds all children (and their children) of the selected objects to the selection. | objects | none |
| [`select_linked_collection_objects.py`](scripts/select_linked_collection_objects.py) | Selects every object in the active object's collection. | an active object | none |

### Modifiers

| Script | What it does | Use in | Settings |
| --- | --- | --- | --- |
| [`apply_all_modifiers.py`](scripts/apply_all_modifiers.py) | Applies every modifier of the selected objects. | objects | none |
| [`smart_apply_modifiers.py`](scripts/smart_apply_modifiers.py) | Applies the modifiers of the selected objects except the kinds you list (by default Bevel, Weighted Normal, Subdivision and Smooth by Angle). | objects | [yes](#smart_apply_modifierspy) |
| [`delete_all_modifiers.py`](scripts/delete_all_modifiers.py) | Removes every modifier of the selected objects without applying them. | objects | none |
| [`turn_off_modifiers.py`](scripts/turn_off_modifiers.py) | Hides every modifier of the selected objects in the viewport and/or renders. | objects | [yes](#turn_off_modifierspy--turn_on_modifierspy) |
| [`turn_on_modifiers.py`](scripts/turn_on_modifiers.py) | Shows every modifier of the selected objects in the viewport and/or renders. | objects | [yes](#turn_off_modifierspy--turn_on_modifierspy) |
| [`apply_booleans.py`](scripts/apply_booleans.py) | Adds a live Boolean modifier to the active object for each other selected mesh, and moves those cutters into a `BOOLEANS` collection, shown as wire. | Object Mode, the cutters, then the base object last (active) | [yes](#apply_booleanspy) |
| [`apply_mirror.py`](scripts/apply_mirror.py) | Shows clickable axis buttons in the 3D Viewport; click one to add a Mirror modifier on that axis (local, around a new empty at the world origin, or across the active object). | a mesh, or meshes plus a pivot object (active); needs a 3D Viewport | [yes](#apply_mirrorpy) |
| [`apply_shading.py`](scripts/apply_shading.py) | Sets Flat, Smooth or Auto Smooth on the selected meshes and on the cutters of their Boolean modifiers. | objects | [yes](#apply_shadingpy) |
| [`gn_simple_deform.py`](scripts/gn_simple_deform.py) | Blender's Simple Deform (Twist, Bend, Taper, Stretch) rebuilt in Geometry Nodes, with a falloff controlled by two ring empties on the deform axis plus an Origin empty for pivot and orientation. | Object Mode, a mesh | [modifier panel](#gn_simple_deformpy) |
| [`proxy_setup.py`](scripts/proxy_setup.py) | Adds a `PROXY_Setup` Geometry Nodes modifier: lighter in the viewport (merge by distance), full mesh at render time. | meshes | [yes](#proxy_setuppy) |

### Objects, lattices and collections

| Script | What it does | Use in | Settings |
| --- | --- | --- | --- |
| [`rotate_z_90.py`](scripts/rotate_z_90.py) | Rotates the selected objects 90° around their own Z axis (works for parented objects and any rotation mode). | Object Mode, objects | [yes](#rotate_z_90py) |
| [`add_selection_to_collection.py`](scripts/add_selection_to_collection.py) | Moves the selected objects into a collection, creating it if needed. | objects | [yes](#add_selection_to_collectionpy) |
| [`generate_lattice_object.py`](scripts/generate_lattice_object.py) | Wraps the selected objects in a new lattice and adds a Lattice modifier to each. | Object Mode, objects | [yes](#generate_lattice_objectpy) |
| [`generate_lattice_edit.py`](scripts/generate_lattice_edit.py) | Wraps the selected vertices in a new lattice; only those vertices are deformed (through a vertex group). | Edit Mode, vertices (one or more meshes) | [yes](#generate_lattice_editpy) |
| [`fix_circle_rotation.py`](scripts/fix_circle_rotation.py) | Rotates a circle mesh by half a segment so its flat sides line up with X and Y, and resizes it. | a circle mesh (active) | [yes](#fix_circle_rotationpy) |
| [`uv_channels.py`](scripts/uv_channels.py) | Renames the first UV map of the selected meshes to `UV_Materials` and adds `UV_Graphics` as a copy of it. Safe to run twice. | Object Mode, meshes | [yes](#uv_channelspy) |

### Adding and viewing

| Script | What it does | Use in | Settings |
| --- | --- | --- | --- |
| [`grid_circle.py`](scripts/grid_circle.py) | Adds a flat disc made only of quads (a square grid warped into a circle) at the 3D cursor, so it subdivides cleanly. | any | [yes](#grid_circlepy) |
| [`rotate_view.py`](scripts/rotate_view.py) | Rolls the 3D Viewport 90° around the axis pointing out of the screen. Only the view changes, not the objects. | needs a 3D Viewport | [yes](#rotate_viewpy) |

## Usage

1. Copy a script from [`scripts/`](scripts), or download the whole
   repository (**Code › Download ZIP**).
2. In Blender 5.3, open the **Text Editor**, then **Text › Open** and pick the script.
3. Select what the script works on (see "Use in" above), then press **Run Script** (Alt+P).
   To change a setting, edit the value at the top of the file and run it again
   (see [Settings](#settings) for what each one accepts).

Most scripts report the result in a small popup and in the system console
(**Window › Toggle System Console** on Windows). `rotate_z_90.py`,
`gn_simple_deform.py` and `uv_channels.py` only run in Object Mode; in another
mode they print a message and do nothing.

Scripts marked "needs a 3D Viewport" use the first 3D Viewport in the window,
so keep one open next to the Text Editor. `circular_inset.py` and
`inset_octagonal.py` need the LoopTools add-on
(**Edit › Preferences › Get Extensions**, search "LoopTools").

More detail on the original scripts, including known limits, is in
[HANDOVER.md](HANDOVER.md#the-scripts).

> **Tip:** I usually include these in a personal add-on created using
> [Scripting Nodes](https://scriptingnodes.com/) by Joshua Knauber.

## Settings

Each script's settings are plain Python variables at the top of the file.
Edit the value, save, and press **Run Script** again (Ctrl+Z first if you
want to redo the previous run with the new value). The types are:

| Type | What to write | Examples |
| --- | --- | --- |
| `int` | a whole number, no decimal point | `8`, `0`, `-90` |
| `float` | a number that may have decimals (a whole number works too) | `1.0`, `0.01`, `2` |
| `bool` | `True` or `False`, with a capital first letter and no quotes | `True` |
| `str` | text in quotes | `"UV_Materials"` |
| option | one of a fixed list of texts, written exactly as listed, in quotes | `'DIFFERENCE'`, `"Linear"` |
| `tuple` | several values in round brackets, separated by commas | `(4, 4, 4)` |
| `set` | a group of texts in curly brackets; `set()` for none | `{'BEVEL', 'SUBSURF'}` |

Values outside the allowed range either raise an error in the system console
or give a result you probably don't want, as noted below. Distances are in
scene units (metres by default).

These scripts have no settings and work on the current selection only:
`align_vertices_linear.py`, `align_vertices_curve.py`,
`loop_tools_circle_fixed_center.py`, `origin_to_selection.py`,
`select_margin_edges.py`, `select_vertices_connected_edges.py`,
`select_cross_faces_edge_rings.py`, `select_hierarchy.py`,
`select_linked_collection_objects.py`, `apply_all_modifiers.py`,
`delete_all_modifiers.py`.

### quad_fill.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `LAYOUT` | `int` | `0` | `0` or more. Numbers past the last layout wrap around (on a hole with 3 layouts, `4` is layout 1). Negative numbers act like `0`. | Rotation of the pattern. `0`: the best layout first, and running again with the new faces still selected gives the next one. `1`, `2`, `3`, …: always that layout, also when re-filling selected faces. The console prints the one used, for example `layout 2/3`. |
| `ALLOW_TRIANGLE` | `bool` | `True` | `True` or `False` | A hole with an odd number of edges can't be all quads. `True` fills it with exactly one triangle, `False` skips that hole. |
| `FALLBACK_FILL` | `bool` | `True` | `True` or `False` | When no pattern fits (very uneven sides): `True` fills the hole with triangles and joins them into quads where it can, `False` skips that hole. |
| `BALANCE_WEIGHT` | `float` | `0.5` | `0` or more; useful range about `0` to `2`. | How the 4 corners are chosen. `0` picks only the sharpest corners; higher values prefer 4 sides of similar length, and above about `1.5` this can win over clear corners. |
| `MAX_LAYOUTS_TRIED` | `int` | `50` | `1` or more | How many corner choices are checked for folded or flat faces before giving up and using `FALLBACK_FILL`. Higher is slower only on holes that are hard to fill. |

### align_vertices_grid.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `GRID_STYLE` | `float` | `2.0` | `1.0` to `4.0`; values outside are treated as `1.0` or `4.0`. | Spacing of the rows and columns. `1` keeps the original (uneven) spacing, `4` makes perfectly equal squares, values between blend the two. |
| `RELAX_ITERATIONS` | `int` | `200` | `1` to `1000` | Smoothing passes for the inner vertices. More gives a straighter grid but is slower on big selections. |

### create_cross_edge_loops.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `SELECT_SURROUNDING_FACES` | `bool` | `False` | `True` or `False` | After the cut, `False` selects the new center vertex of each face, `True` the faces around it. |

### extrude_along_edge_flow_linear.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `EXTRUSION_LENGTH` | `float` | `0.5` | Any number, usually `0.01` to `10.0`. Negative extrudes the other way. | Extrusion distance. |
| `PARALLEL_THRESHOLD` | `float` | `0.6` | `0.0` to `1.0` | How parallel an edge must be to the selected loop to be ignored as a direction to follow (`0.6` is about 53°). |

### extrude_along_arc_projection_curved.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `EXTRUSION_LENGTH` | `float` | `0.5` | Any number, usually `0.01` to `10.0`. Negative extrudes the other way. | Extrusion distance. |
| `CURVE_CONTINUITY` | `float` | `0.1` | `-1.0` to `1.0` | How straight the incoming edges must be for the extrusion to keep curving; below this it goes straight. |

### extrude_along_perpendicular_normals.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `EXTRUSION_LENGTH` | `float` | `0.5` | Any number, usually `0.01` to `10.0`. Negative (for example `-0.5`) extrudes inward. | Extrusion distance along the vertex normals. |

### radial_connection_reduction.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `EXTRUSION` | option | `"No Extrusion"` | `"No Extrusion"`, `"Linear"`, `"Curved"`, `"Perpendicular"` (anything else means no extrusion) | Extrude the loop first, the same way as the three extrude scripts. |
| `WIDTH` | `float` | `0.25` | Any number, usually `0.01` to `10.0` | Extrusion distance; not used with `"No Extrusion"`. |
| `OFFSET_1` | `int` | `0` | `0` or `1` (higher values repeat) | Which vertex the first "every other vertex" pass starts from. |
| `OFFSET_2` | `int` | `0` | `0` or `1` (higher values repeat) | The same for the second pass. |
| `PARALLEL_THRESHOLD` | `float` | `0.6` | `0.0` to `1.0` | For `"Linear"`: see [extrude_along_edge_flow_linear.py](#extrude_along_edge_flow_linearpy). |
| `CURVE_CONTINUITY` | `float` | `0.1` | `-1.0` to `1.0` | For `"Curved"`: see [extrude_along_arc_projection_curved.py](#extrude_along_arc_projection_curvedpy). |
| `VERBOSE` | `bool` | `False` | `True` or `False` | Print every step to the system console, for debugging. |

### circular_inset.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `FIRST_INSET` | `float` | `20.0` | `0.0` to `100.0` (%) | First inset, as a percentage of the average face size. |
| `EDGE_SLIDE` | `float` | `0.5` | `0.0` to `1.0` | Slide of the circle ring along the edges. |
| `DEPTH` | `float` | `0.5` | Any number; negative goes outward | Depth of the three extrusions together, multiplied by the ring's edge length. |
| `EXTRUSION_1`, `EXTRUSION_2`, `EXTRUSION_3` | `float` | `0.1`, `0.4`, `0.1` | `0.0` or more, at least one above `0` | Share of the depth each of the three extrusions takes. |
| `SECOND_INSET` | `float` | `0.1` | `0.0` to `100.0` (%) | Inset of the bottom face. |
| `EXTRUDE_USING_NORMALS` | `bool` | `False` | `True` or `False` | `True` extrudes along the face normals instead of straight down. |

### inset_octagonal.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `SIZE` | `float` | `50.0` | `0.001` to `100.0` (%) | Octagon size, as a percentage of the edges around each vertex. |
| `EDGE_SLIDE` | `float` | `0.25` | `0.0` to `1.0` | Slide of the first ring along the edges. |
| `FIRST_INSET` | `float` | `10.0` | `0.0` to `100.0` (%) | First inset. |
| `DEPTH` | `float` | `3.0` | Any number; negative goes outward | Depth of the three extrusions together, multiplied by the ring's edge length. |
| `EXTRUSION_1`, `EXTRUSION_2`, `EXTRUSION_3` | `float` | `1.0`, `5.0`, `1.0` | `0.0` or more, at least one above `0` | Share of the depth each of the three extrusions takes. |
| `SECOND_INSET` | `float` | `20.0` | `0.0` to `100.0` (%) | Inset of the bottom face. |
| `EXTRUDE_USING_NORMALS` | `bool` | `False` | `True` or `False` | `True` extrudes along the face normals instead of straight down. |

### select_edges_adjacent_faces.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `DESELECT_TRIANGLES` | `bool` | `True` | `True` or `False` | Leave triangles out of the selection. |

### switch_to_edit_mode.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `SELECT_MODE` | option | `'Vertex'` | `'Vertex'`, `'Edge'`, `'Face'` (capital first letter). An empty `''` means `'Vertex'`; anything else keeps the current select mode. | Select mode to use in Edit Mode. |

### smart_apply_modifiers.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `SKIP_MODIFIER_TYPES` | `set` of texts | `{'BEVEL', 'WEIGHTED_NORMAL', 'SUBSURF'}` | Blender modifier type names in capitals, for example `'MIRROR'`, `'ARRAY'`, `'SOLIDIFY'`; `set()` to apply everything | Modifier types that are kept, not applied. |
| `SKIP_NODE_GROUPS` | `set` of texts | `{"Smooth by Angle"}` | Node group names, written exactly as in Blender; `set()` for none | Geometry Nodes modifiers (by node group name) that are kept, not applied. |

### turn_off_modifiers.py / turn_on_modifiers.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `AFFECT_VIEWPORT` | `bool` | `True` | `True` or `False` | Change the modifiers' visibility in the viewport. |
| `AFFECT_RENDER` | `bool` | `True` | `True` or `False` | Change the modifiers' visibility in renders. |

### apply_booleans.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `BOOL_OPERATION` | option | `'DIFFERENCE'` | `'DIFFERENCE'`, `'UNION'`, `'INTERSECT'` | Boolean operation. |
| `BOOL_SOLVER` | option | `'EXACT'` | `'EXACT'`, `'FLOAT'` (fast), `'MANIFOLD'`; the old name `'FAST'` also works | Boolean solver. |
| `CUTTER_COLLECTION` | `str` | `"BOOLEANS"` | Any text | Collection the cutters are moved into (created if needed). |
| `CUTTER_DISPLAY` | option | `'WIRE'` | `'BOUNDS'`, `'WIRE'`, `'SOLID'`, `'TEXTURED'` | How the cutters are shown in the viewport. |

### apply_mirror.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `BUTTON_RADIUS` | `int` | `15` | `5` to `50` (pixels) | Size of the clickable axis buttons. |
| `GIZMO_SIZE` | `float` | `1.25` | `0.5` to `5.0` | Length of the outer axes, relative to half the object's size. |
| `INNER_GIZMO_RATIO` | `float` | `0.5` | `0.1` to `0.9` | Length of the inner axes, relative to the outer ones. |
| `EMPTY_COLLECTION` | `str` | `"EMPTIES"` | Any text | Collection for the empties made by the inner buttons. |
| `MIRROR_CLIPPING` | `bool` | `True` | `True` or `False` | The Mirror modifier's Clipping option. |
| `MIRROR_MERGE` | `bool` | `True` | `True` or `False` | The Mirror modifier's Merge option. |

How to use the gizmo: the solid outer buttons mirror on the object's own axis,
the hollow inner buttons mirror around a new empty at the world origin. With
several objects selected, the selected ones are mirrored across the active
object. Click empty space, right-click or press Esc to cancel.

### apply_shading.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `SHADE_MODE` | option | `'SMOOTH'` | `'FLAT'`, `'SMOOTH'`, `'AUTO_SMOOTH'` | Shading to apply. Flat and Smooth also remove Auto Smooth modifiers left from before. |
| `AUTO_SMOOTH_ANGLE` | `float` | `30.0` | `0.0` to `180.0` (degrees) | Angle for Auto Smooth; only used with `'AUTO_SMOOTH'`. |

### gn_simple_deform.py

No settings at the top: every control is an input on the modifier, so you can
change it after running the script. For reference:

| Modifier input | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| Mode | menu | Twist | Twist, Bend, Taper, Stretch | Which deform to apply. |
| Axis | menu | Z | X, Y, Z | Axis the deform runs along, in the Origin empty's space. |
| Angle | angle | 90° | Any angle | Total twist or bend between the two falloff empties (Twist and Bend only). |
| Factor | float | 0.5 | Any number; `0` does nothing, negative goes the other way | Amount of taper or stretch (Taper and Stretch only). |
| Origin | object | the added Origin empty | Any object | Pivot and orientation of the deform. |
| Use Falloff | bool | on | on / off | Off deforms evenly across the whole mesh. |
| Falloff Start / Falloff End | object | the added ring empties | Any objects, apart along the axis | Where the deform starts and where it reaches full strength. |
| Invert | bool | off | on / off | Swaps start and end. |

`GROUP_NAME` (`str`, `"GN Simple Deform"`) is the name of the node group the
script creates and reuses; change it only if you want a separate copy.

### proxy_setup.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `DISTANCE` | `float` | `0.01` | `0` or more. `0` merges only vertices at exactly the same spot. The script doesn't stop a negative value, but it is not useful. | Starting value of the modifier's Distance input: in the viewport, vertices closer than this are merged. You can change it later in the modifier panel. |
| `GROUP_NAME` | `str` | `"PROXY_Setup"` | Any non-empty text | Name of the node group. It is reused if it already exists, so a new `DISTANCE` only applies to a new group: delete or rename the old one first. |

### rotate_z_90.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `ANGLE_DEGREES` | `int` or `float` | `90` | Any number. Negative turns the other way; `360` (or any multiple) changes nothing. | How far each selected object turns around its own Z axis, in degrees. |
| `CLOCKWISE` | `bool` | `False` | `True` or `False` | `False` turns counter-clockwise when you look down from +Z (Blender's positive direction), `True` clockwise. |

### add_selection_to_collection.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `COLLECTION_NAME` | `str` | `"MyNewCollection"` | Any text; empty means `"Collection"` | Collection the selected objects are moved into (they leave their other collections). If the scene already has one with this name it is used, otherwise a new one is made. |

### generate_lattice_object.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `GRID_SIZE` | `tuple` of 3 `int` | `(4, 4, 4)` | Each `2` to `50` | Lattice resolution on X, Y and Z. |
| `INTERPOLATION` | option | `'KEY_LINEAR'` | `'KEY_LINEAR'`, `'KEY_CARDINAL'`, `'KEY_CATMULL_ROM'`, `'KEY_BSPLINE'` | How the lattice bends the mesh between its points. |
| `LATTICE_NAME` | `str` | `"MFTK_Lattice"` | Any text | Base name; `_01`, `_02`, … is added. |
| `FLAT_THICKNESS` | `float` | `0.1` | `0.01` to `1.0` | Minimum lattice thickness for flat selections, as a fraction of its largest side, so it can still deform them. |

### generate_lattice_edit.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `GRID_SIZE` | `tuple` of 3 `int` | `(4, 4, 4)` | Each `2` to `50` | Lattice resolution on X, Y and Z. |
| `LATTICE_PADDING` | `float` | `2.0` | `1.0` to `10.0` | Lattice size relative to the selected vertices (`1` fits them exactly). |
| `LATTICE_NAME` | `str` | `"MFTK_Lattice"` | Any text | Base name; `_01`, `_02`, … is added. |
| `FLAT_THICKNESS` | `float` | `0.1` | `0.01` to `1.0` | Minimum lattice thickness for flat selections, as a fraction of its largest side. |

### fix_circle_rotation.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `TARGET_SIZE` | `float` | `2.0` | More than `0` | Width and depth (X and Y) of the circle after the fix. |

### uv_channels.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `MATERIALS_UV` | `str` | `"UV_Materials"` | Any non-empty text, different from `GRAPHICS_UV`. An empty name gives an error and Blender uses `UVMap` instead. | Name given to the first UV map (channel 1). |
| `GRAPHICS_UV` | `str` | `"UV_Graphics"` | Any non-empty text, different from `MATERIALS_UV`. | Name of the second UV map (channel 2), created as a copy of the first. |

Meshes that already have a UV map with these names are left as they are, so
if you change a name, run it on meshes that don't have the old names yet.

### grid_circle.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `SUBDIVISIONS` | `int` | `8` | `1` or more. `0` stops with an error, a negative number adds an empty mesh, a decimal number stops with an error. | Quads across the disc: the disc has `SUBDIVISIONS × SUBDIVISIONS` faces. |
| `RADIUS` | `float` | `1.0` | More than `0`. `0` gives a disc collapsed to a point. | Radius of the disc (at `ROUNDNESS = 1`). |
| `ROUNDNESS` | `float` | `1.0` | `0.0` to `1.0`. Below `0` the corners stick out past the square; above `1` they are pulled in past the circle. | `0` is a flat square grid (corners at `RADIUS × √2`), `1` a full circle, values between blend the two. |

### rotate_view.py

| Setting | Type | Default | Allowed values | What it does |
| --- | --- | --- | --- | --- |
| `ANGLE_DEGREES` | `int` or `float` | `90` | Any number. Negative rolls the other way. | How far the 3D Viewport rolls around the axis pointing out of the screen, in degrees. |

## Requirements

- Blender 5.3. Other versions are not tested; `gn_simple_deform.py` in
  particular relies on the modifier input API introduced in Blender 5.2.
- `circular_inset.py` and `inset_octagonal.py` also need the LoopTools add-on.

## Running the tests

The tests run in a background Blender. Every script is loaded to check it
works in this Blender version and registers nothing; the original seven
scripts are also run and their results checked:

```bash
blender -b --factory-startup --python-exit-code 1 --python tests/run_tests.py
```

See [HANDOVER.md](HANDOVER.md#running-the-tests) for comparing two versions.

## Contributing

Bug reports and ideas are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).
Please report security problems privately, as described in [SECURITY.md](SECURITY.md).

Project documentation: [HANDOVER.md](HANDOVER.md) for people,
[AGENTS.md](AGENTS.md) for AI coding assistants.

## License

[GPL-3.0-or-later](LICENSE), the same license as Blender.
