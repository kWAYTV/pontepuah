"""Age: hollows get darker and what sticks out gets lighter, point by point."""
from math import cos, pi, sin, sqrt

from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree

from shapes.model import Model

RAYS = 28


def aged(model, reach=0.5, shade=0.65, stain=None, stained=0.0, mottle=0.08):
    """The same model with a colour at every point. `stain` is a tint that gathers in the hollows and runs down."""
    points = [point for face, _ in model.faces for point in face]
    faces, start = [], 0
    for face, _ in model.faces:
        faces.append(tuple(range(start, start + len(face))))
        start += len(face)
    solid = BVHTree.FromPolygons(points, faces, epsilon=0)
    normals = _normals(model)
    light, made = {}, Model()
    for face, color in model.faces:
        own = _normal(face)
        middle = sum(face, Vector()) / len(face)
        large = max((point - middle).length for point in face) > reach * 0.6
        tints = []
        for corner in face:
            # The corners of a large wall sit in a joint, so its shade is measured further in.
            point = corner.lerp(middle, 0.35) if large else corner
            key = _key(corner)
            normal = normals[key]
            if large or normal.dot(own) < 0.5:
                normal = own
            spot = (_key(point), round(normal.x, 1), round(normal.y, 1), round(normal.z, 1))
            if spot not in light:
                light[spot] = _openness(solid, point, normal, reach)
            open_part = light[spot]
            strength = (1 - shade * (1 - open_part) ** 1.1) * (1 + mottle * noise.noise(point * 2.3) + mottle * noise.noise(point * 9))
            tint = color
            if stain:
                streak = 0.5 + 0.5 * noise.noise(Vector((point.x * 9, point.y * 9, point.z * 1.6)))
                amount = min(1, stained * (0.35 + 1.1 * (1 - open_part) + 0.9 * (streak - 0.45)))
                tint = tuple(c + (s - c) * max(0, amount) for c, s in zip(color, stain))
            tints.append(tuple(min(1, max(0, c * strength)) for c in tint))
        made.faces.append((face, tints))
    return made


def _key(point):
    return round(point.x, 3), round(point.y, 3), round(point.z, 3)


def _normal(face):
    total = Vector()
    for a, b in zip(face, [*face[1:], face[0]]):
        total += a.cross(b)
    return total.normalized() if total.length > 1e-12 else Vector((0, 0, 1))


def _normals(model):
    sums = {}
    for face, _ in model.faces:
        normal = _normal(face)
        for point in face:
            key = _key(point)
            sums[key] = sums.get(key, Vector()) + normal
    return {key: total.normalized() if total.length > 1e-6 else Vector((0, 0, 1)) for key, total in sums.items()}


def _openness(solid, point, normal, reach):
    """How much of the sky above a point is free, with the ground counted as an obstacle."""
    side = normal.orthogonal().normalized()
    other = normal.cross(side)
    start = point + normal * reach * 0.012
    free = 0
    for i in range(RAYS):
        up = sqrt((i + 0.5) / RAYS)
        turn = i * pi * (3 - sqrt(5))
        out = sqrt(1 - up * up)
        ray = side * out * cos(turn) + other * out * sin(turn) + normal * up
        distance = solid.ray_cast(start, ray, reach)[3]
        if ray.z < -0.05 and start.z > 0:
            ground = -start.z / ray.z
            distance = min(distance or ground, ground) if ground < reach else distance
        free += 1 if distance is None else min(1, distance / reach)
    return free / RAYS
