"""Words in a plain printed typeface, for signs with small letters and accents."""
import bpy

from shapes.walls import panel

CAPITAL = 0.729
"""How tall a capital is for a font size of 1."""


def printed(wall, text, u, v, height, color, reach=0.05):
    """Starts at `u`, standing on `v`, with capitals of that height. Returns where the next word starts."""
    curve = bpy.data.curves.new("words", "FONT")
    curve.body, curve.size, curve.resolution_u = text, height / CAPITAL, 2
    words = bpy.data.objects.new("words", curve)
    bpy.context.collection.objects.link(words)
    bpy.context.view_layer.update()
    flat = words.to_mesh()
    for face in flat.polygons:
        corners = [flat.vertices[i].co for i in face.vertices]
        outline = [(u + corner.x, v + corner.y) for corner in corners]
        panel(wall, outline if face.normal.z > 0 else outline[::-1], color, reach)
    width = max((vertex.co.x for vertex in flat.vertices), default=0)
    words.to_mesh_clear()
    bpy.data.objects.remove(words)
    bpy.data.curves.remove(curve)
    return u + width + height * 0.45
