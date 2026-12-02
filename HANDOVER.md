# Handover

Everything needed to maintain **blender-scripts** without the original author.
A compact version for AI assistants is in [AGENTS.md](AGENTS.md).

## What this is

Thirty-eight standalone Python scripts for Blender 5.3, run from Blender's
Text Editor (**Run Script**). They are not an add-on: there is no `bl_info`,
no extension manifest and nothing to install. Each script runs once and
registers nothing: no operators, no menu entries, no redo panel. The one
exception is `apply_mirror.py` (see [The MFTK scripts](#the-mftk-scripts)). Settings are constants at the
top of each file. There are no releases; people copy scripts from the
repository.

The repository is public at <https://github.com/mttfntn/blender-scripts>,
licensed GPL-3.0-or-later. It is not a fork.

## What you need

- Blender **5.3** (the only supported version). Locally it was installed at
  `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`.
- Python 3 (any recent version) for `tests/compare.py`, which doesn't
  import Blender.
- `git` and push access to the repository.

## How the code is organized

| Path | Purpose |
| --- | --- |
| `scripts/rotate_z_90.py` | `rotate_objects()`: rotate selected objects around their own Z. |
| `scripts/grid_circle.py` | `add_grid_circle()`: quad-grid disc at the 3D cursor. |
| `scripts/gn_simple_deform.py` | `add_simple_deform()`: builds the "GN Simple Deform" node group, modifier and empties. |
| `scripts/uv_channels.py` | `setup_uv_channels()`: `UV_Materials` + `UV_Graphics`. |
| `scripts/proxy_setup.py` | Adds the "PROXY_Setup" Geometry Nodes modifier (runs top to bottom). |
| `scripts/quad_fill.py` | `quad_fill()`: fills selected holes with quads, picking reduction patterns from the side edge counts. |
| `scripts/rotate_view.py` | `rotate_view()`: rolls the 3D Viewport. |
| `scripts/*.py` (the other 31) | The MFTK modeling, selection, modifier and lattice tools; see [The MFTK scripts](#the-mftk-scripts) and the README table. |
| `tests/run_tests.py` | Test suite, run inside background Blender. |
| `tests/compare.py` | Diffs two `run_tests.py --json` result files. |
| `manifest.json` | Name and supported Blender version. Read by CI and the Blender badge. |
| `.github/workflows/tests.yml` | CI: tests on every push to `main` and every pull request. |
| `.github/ISSUE_TEMPLATE/`, `.github/pull_request_template.md` | Issue forms and PR template. |
| `CONTRIBUTING.md`, `SECURITY.md` | Contributor and security-report guides. |
| `HANDOVER.md`, `AGENTS.md` | This file and its AI-assistant version. |

### The common script pattern

Every script follows the same shape; keep it when adding one:

1. SPDX license line and a module docstring saying what it does and how to run it.
2. Settings as module-level constants at the top (`ANGLE_DEGREES`,
   `SUBDIVISIONS`, `MATERIALS_UV`, ...), so users can edit them without
   reading the code.
3. The work in plain functions that take their inputs as arguments (the
   settings are the defaults), so the tests can call them with other values.
4. `if __name__ == "__main__":` checks the context (for example Object Mode,
   an active mesh), calls the function once and prints a one-line result.
5. Nothing is registered: no operator classes, no menu entries, no handlers.
   The tests check this.

### The MFTK scripts

31 scripts were added later from the author's MFTK toolkit. They follow a
slightly different shape, kept as it is:

- A settings block at the top whose comments give each setting's range and default.
- A core function named after the file (for example `apply_booleans()`,
  `create_cross_loop_cuts()`) that returns `(success, message)`.
- `main()` checks the mode, calls it and passes the message to
  `show_result()`, which prints it and shows a small popup.

Exceptions to know about:

- `apply_mirror.py` registers a modal operator
  (`VIEW3D_OT_clickable_mirror_gizmo`) to draw clickable axis buttons, and
  needs a 3D Viewport. It's the only script that registers anything.
- `origin_to_selection.py` and `radial_connection_reduction.py` override the
  context with the first 3D Viewport, so they need one open.
- `circular_inset.py` and `inset_octagonal.py` call LoopTools operators and
  fail without that add-on.
- `switch_to_edit_mode.py` only prints, no popup.

The tests only load these scripts (load without errors, SPDX line, nothing
registered on load); their core functions were smoke-tested by hand in
background Blender 5.3 when they were added, except the five above that need
a viewport or LoopTools.

## The scripts

### rotate_z_90.py
Rotates each selected object around a Z axis through its own origin, in world
space, by rebuilding `matrix_world` (so rotation mode and parenting don't
matter). Settings: `ANGLE_DEGREES`, `CLOCKWISE`. Object Mode only.

### grid_circle.py
Builds an (n+1)×(n+1) grid on [-1, 1]², maps each vertex with the elliptical
square-to-disc mapping `x·√(1−y²/2), y·√(1−x²/2)`, blends with the square by
Roundness, scales by Radius. All faces are quads. Settings: `SUBDIVISIONS`,
`RADIUS`, `ROUNDNESS`. The object is added at the 3D cursor.

### gn_simple_deform.py (the main feature)
Adds a Geometry Nodes modifier to the active mesh (Object Mode only) and
creates three empties:

- `SD_Origin`: pivot and orientation of the deform.
- `SD_Falloff_A` / `SD_Falloff_B`: rings parented to the Origin, locked to
  slide along local Z, placed at the mesh's lowest and highest points.

Data flow in the node group (`build_node_group`):

1. Positions go into Origin space (inverse of the Origin's transform), then
   into "axis space": a cyclic swizzle makes the chosen Axis local Z.
2. The falloff `t` is the position along Z between A and B, clamped to 0..1.
   With Use Falloff off, A and B are replaced by the mesh's min/max along the
   axis. Invert swaps A and B. Twist, Taper and Stretch pass `t` through the
   "Falloff Shape" Float Curve; Bend uses `t` directly so it keeps its length.
3. The deform works like Blender's Simple Deform limits: before A nothing moves,
   between A and B the deform grows, past B the shape continues rigidly.
   Twist rotates by Angle·falloff; Bend wraps the A→B segment around a circle of
   radius length/Angle and continues past B along the tangent; Taper scales
   X/Y by 1 + Factor·falloff; Stretch lengthens by Factor and thins X/Y to keep
   the volume.
4. Results go back through the swizzle and the Origin transform into Set
   Position. The falloff value is stored as the `falloff` point attribute.

The node group is built once and reused by name ("GN Simple Deform").

### uv_channels.py
For each selected mesh: renames UV map 1 to `UV_Materials` (or creates it if
the mesh has none), adds `UV_Graphics` as a bulk copy (`foreach_get/set`), and
keeps `UV_Materials` active and used for rendering. Names that already exist
are left alone, so it is safe to run twice. Object Mode only, because UV
changes made from Python in Edit Mode are overwritten when leaving it.

### proxy_setup.py
Builds the "PROXY_Setup" group: Merge by Distance (`DISTANCE`, mode All) feeds
a Switch driven by Is Viewport, so the viewport shows the merged mesh and
renders use the original. Skips meshes that already have it.

### quad_fill.py
Edit Mode only. Selected border edges (edges with at most one face) are
ordered into closed loops; each loop is filled on its own. For a loop of n
edges it tries corner sets (all vertices for n <= 24, otherwise the 12
sharpest plus 16 evenly spaced) and scores them by turning angle minus
`BALANCE_WEIGHT` times how far the sides are from n/4. For each corner set it
tries the 8 orientations until `plan_rows(bottom, right, top, left)` accepts
one: with h = bottom − top and v = right − left (h >= v >= 0) it stacks
`(h−v)//2` "shrink2" rows, v "corner" rows, one "triangle" row if the edge
count is odd, and grid rows for the rest of the left side (it fails if the
left side is too short). `layout_faces` builds them: "shrink2" (3-1, 4-2,
5-3: outer bottom columns turn into the sides, the inner ones end on a line
of new vertices halfway up, trapezoids join that line to the row above),
"corner" (1-2, 2-3: a split vertex under the middle top edge, plus an edge
across to the extra right-side vertex, splitting the columns on its way).
Vertices get square coordinates directly, with no relaxing: columns take
the u of the bottom side's vertices below the changing rows and of the top
side's above them, rows run straight from a left to a right side vertex.
`build_patch` maps them onto the Coons patch of the 4 sides, so the fill
follows the border's curvature. The first layout with no
flat face and no neighbouring faces bent more than ~70° wins (up to
`MAX_LAYOUTS_TRIED`); otherwise `FALLBACK_FILL` triangle-fills and joins
triangles. `layout_variants` lists the other fills for the same corners
(all 8 orientations × changing rows in the middle / at the start / at the
end, duplicates removed by `signature`, the border vertices each face uses).
If faces are selected when the script runs, each connected group is removed
(`clear_fill`, border kept) and filled with the variant after the one it
matches, so re-running cycles; nothing is stored on the mesh. `LAYOUT` > 0
uses that variant number instead (wrapping), for new and re-filled holes. New faces
copy material and smooth shading from a neighbour, get normals matching it, and are selected. UVs are not interpolated.

### rotate_view.py
Finds the first 3D Viewport in the current window and calls
`view3d.view_roll` with `ANGLE_DEGREES`.

## How to make a change

1. Edit the script in `scripts/`.
2. Run the tests (below). If you fix a bug, add a check for it to
   `tests/run_tests.py` first and watch it fail.
3. For refactors, compare results before and after (below): there must be no
   differences you can't explain.
4. Try it once in a real Blender: open the script in the Text Editor, Run Script.
5. Commit with a message that says how you verified it.

## Running the tests

```bash
blender -b --factory-startup --python-exit-code 1 --python tests/run_tests.py
```

Exit code 0 and `8 tests, 0 failure(s)` means pass. Use a scratch profile so
your own Blender settings and add-ons are never involved:

```bash
BLENDER_USER_RESOURCES=/tmp/blender-scratch blender -b --factory-startup --python-exit-code 1 --python tests/run_tests.py
```

Comparing two versions (for example the last commit against your changes):

```bash
git worktree add ../bs-before HEAD
blender -b --factory-startup --python tests/run_tests.py -- --scripts ../bs-before/scripts --json before.json
blender -b --factory-startup --python tests/run_tests.py -- --json after.json
python tests/compare.py before.json after.json
```

The tests can't open a UI window, so `rotate_view.py` is only tested for its
viewport lookup, and `proxy_setup.py` only in viewport mode.

## Updating to a new Blender version

The only supported version is set in three places that must agree:
`manifest.json` (`blender_version`, `blender_download`), and the
`BLENDER_VERSION`, `BLENDER_SERIES` and `BLENDER_SHA256` values in
`.github/workflows/tests.yml` (checksum from
`https://download.blender.org/release/BlenderX.Y/blender-X.Y.Z.sha256`, the
`linux-x64.tar.xz` line). CI fails if the workflow and manifest disagree.

## Things to know

- **Modifier inputs (Blender 5.2+)**: set with
  `mod.properties.inputs.<identifier>.value = ...`. The old
  `mod["Socket_N"] = ...` raises `TypeError`. Menu inputs take the item name
  as a string (`"Bend"`).
- **Background refresh**: setting a modifier input from Python in background
  mode doesn't re-evaluate the object; call `obj.update_tag()` (the tests do).
- **Re-running scripts** applies them again (rotates again, adds another
  disc or modifier) and reuses node groups by name. If you change a node
  group's layout, delete the old group from the .blend (or rename
  `GROUP_NAME`) before testing, otherwise the old one is reused.
- **Merge by Distance** has a "Mode" menu input in 5.x, not a `.mode` property.

## Known limits

- `gn_simple_deform.py`: the falloff rings are placed on, and locked to, the
  Z axis. Changing Axis to X or Y keeps working but the rings must be moved
  by hand (unlock their X/Y location first); with falloff on and both rings
  on Z the deform does nothing until they are moved apart along the new axis.
- `gn_simple_deform.py`: distances are measured in the deformed object's local
  space, so a scaled object scales the falloff too.
- `rotate_view.py` uses the first 3D Viewport in the window, which may not be
  the one under the mouse; in Quad View, locked panes may not roll.
- `quad_fill.py`: holes are treated as 4-sided patches, so very uneven
  holes (for example a long side opposite a 1-edge side) may get odd corner
  choices or the triangle-fill fallback; new faces have no UVs.
- Without a redo panel, options can't be tweaked after running: change the
  constants and run again (Ctrl+Z first to undo the previous run).
- Running a script through a remote socket (for example a Blender MCP server)
  may not create an undo step.
