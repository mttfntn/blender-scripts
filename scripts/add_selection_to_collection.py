# SPDX-License-Identifier: GPL-3.0-or-later
"""Add Selection To Collection - MFTK tool.

Moves the selected objects into a collection of the current scene.
Used by the MFTK add-on, and runnable on its own from the Text Editor.
"""

import bpy

# ===========================================================================
# SETTINGS - change these values to control the script
# ===========================================================================
COLLECTION_NAME = "MyNewCollection"   # Collection to move the objects into. Any text | Default: "MyNewCollection"
                                      # If the scene already has a collection with this name, the objects
                                      # go into it; otherwise a new one is made. Empty = "Collection".
# ===========================================================================


def add_selection_to_collection(collection_name: str = "") -> tuple[bool, str]:
    """Move the selected objects into `collection_name`, creating it if needed. Returns (success, message)."""
    if bpy.ops.object.mode_set.poll():
        bpy.ops.object.mode_set(mode='OBJECT')
    selected_objects = bpy.context.selected_objects
    if not selected_objects:
        success, message = False, "Select one or more objects first"
        return success, message

    name = collection_name.strip() or "Collection"
    scene = bpy.context.scene
    collection = next((c for c in scene.collection.children_recursive if c.name == name), None)
    if collection is None:
        existing = bpy.data.collections.get(name)
        if existing is not None and not existing.objects and not existing.children:
            # An empty, unused collection with this name: put it in the scene and use it
            collection = existing
        else:
            # New collection (Blender adds .001 if the name is taken outside this scene)
            collection = bpy.data.collections.new(name)
        scene.collection.children.link(collection)

    for obj in selected_objects:
        for old_collection in list(obj.users_collection):
            if old_collection != collection:
                old_collection.objects.unlink(obj)
        if collection not in obj.users_collection:
            collection.objects.link(obj)

    success, message = True, f"Moved {len(selected_objects)} objects into '{collection.name}'"
    return success, message


# ---------------------------------------------------------------------------
# Run from the Text Editor (Alt P). The MFTK add-on calls the function above
# directly, so this part only runs when the script is started by hand.
# ---------------------------------------------------------------------------

def main():
    show_result(*add_selection_to_collection(COLLECTION_NAME))


def show_result(success, message):
    """Print the result and show it in a small popup."""
    print(message)

    def draw(self, context):
        self.layout.label(text=message)

    bpy.context.window_manager.popup_menu(draw, title="MFTK", icon='INFO' if success else 'ERROR')


if __name__ == "__main__":
    main()
