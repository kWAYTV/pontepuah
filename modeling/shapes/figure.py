"""People in clay: 1.75 m tall, facing +x, with their left hand on +y. Poses say where hands and feet go."""
from math import cos, radians, sin

from mathutils import Matrix, Vector

from shapes.limbs import limb
from shapes.solids import ellipsoid

UPPER_ARM, FOREARM = 0.3, 0.26
THIGH, SHIN = 0.45, 0.43


def joint(start, end, first, second, hint):
    """Where the elbow or knee falls between two points, bending towards `hint`."""
    start, end, hint = Vector(start), Vector(end), Vector(hint)
    line = end - start
    reach = min(line.length, (first + second) * 0.999)
    along = line.normalized()
    ahead = (first**2 - second**2 + reach**2) / (2 * reach)
    aside = max(0, first**2 - ahead**2) ** 0.5
    bend = hint - along * hint.dot(along)
    return start + along * ahead + bend.normalized() * aside, start + along * reach


def ring_body(clay, sections, color, facing=(1, 0, 0), sides=16, square=0.85):
    """Torsos, coats and skirts: (point, half width, half depth) from the bottom up."""
    limb(clay, sections, color, sides=sides, up=facing, square=square)


def torso(clay, hips, neck, color, facing=(1, 0, 0), broad=1.0, stout=1.0, hem=None, flare=1.0):
    """From the hips to the base of the neck. `hem` hangs a jacket below the hips."""
    hips, neck, facing = Vector(hips), Vector(neck), Vector(facing).normalized()
    spine = neck - hips
    chest = facing * 0.02

    def at(part):
        return hips + spine * part

    sections = [(at(0.0), 0.165 * broad, 0.115 * stout), (at(0.28), 0.152 * broad, 0.108 * stout), (at(0.6) + chest, 0.178 * broad, 0.125 * stout)]
    sections += [(at(0.82) + chest, 0.19 * broad, 0.112 * stout), (at(0.93), 0.155 * broad, 0.09), (at(1.02), 0.066, 0.062)]
    if hem:
        sections = [(Vector(hem), 0.18 * broad * flare, 0.13 * stout * flare), (at(0.0), 0.176 * broad, 0.125 * stout), *sections[1:]]
    ring_body(clay, sections, color, facing)
    left, right = shoulders(neck, facing, 0.165 * broad)
    limb(clay, [(left, 0.062, 0.06), (neck - Vector((0, 0, 0.035)), 0.085, 0.06), (right, 0.062, 0.06)], color, sides=10, up=facing)


def shoulders(neck, facing=(1, 0, 0), width=0.175, drop=0.085):
    """Left and right shoulder joints."""
    facing = Vector(facing).normalized()
    left = Vector((0, 0, 1)).cross(facing)
    return tuple(Vector(neck) + left * side * width - Vector((0, 0, drop)) for side in (1, -1))


def arm(clay, shoulder, hand, hint, sleeve, skin, thick=1.0, reach=None, bare=False, fist=False, palm=(0, 0, -1)):
    """`reach` is where the fingers point. Returns the end of the sleeve."""
    elbow, wrist = joint(shoulder, hand, UPPER_ARM, FOREARM, hint)
    shoulder = Vector(shoulder)
    if bare:
        path = [(shoulder + (shoulder - elbow) * 0.08, 0.05), (shoulder.lerp(elbow, 0.2), 0.062), (shoulder.lerp(elbow, 0.5), 0.056), (elbow, 0.041), (elbow.lerp(wrist, 0.3), 0.047), (wrist, 0.029)]
    else:
        path = [(shoulder + (shoulder - elbow) * 0.03, 0.05), (shoulder.lerp(elbow, 0.25), 0.061), (shoulder.lerp(elbow, 0.7), 0.055), (elbow, 0.054), (elbow.lerp(wrist, 0.45), 0.049), (wrist.lerp(elbow, 0.06), 0.045)]
    limb(clay, [(p, r * thick, r * thick) for p, r in path], sleeve, sides=10)
    fingers = Vector(reach) if reach else wrist - elbow
    fingers.normalize()
    ellipsoid(clay, shoulder, (0.057 * thick,) * 3, sleeve, rings=6, sides=8)
    palm = Vector(palm)
    if fist:
        size = min(1.2, thick)
        grip = [(wrist - fingers * 0.03, 0.027, 0.024), (wrist + fingers * 0.02, 0.036, 0.03), (wrist + fingers * 0.05, 0.044, 0.036), (wrist + fingers * 0.09, 0.043, 0.036), (wrist + fingers * 0.105, 0.032, 0.026)]
        limb(clay, [(p, w * size, d * size) for p, w, d in grip], skin, sides=8, square=0.75)
        return wrist
    limb(clay, [(wrist - fingers * 0.03, 0.026, 0.022), (wrist + fingers * 0.04, 0.041, 0.019), (wrist + fingers * 0.085, 0.041, 0.017), (wrist + fingers * 0.135, 0.034, 0.013), (wrist + fingers * 0.17, 0.02, 0.009)], skin, sides=8, up=palm)
    thumb = palm.cross(fingers)
    if thumb.length > 0.1:
        thumb = thumb.normalized() * (1 if thumb.x + thumb.z >= 0 else -1)
        limb(clay, [(wrist + fingers * 0.02 + thumb * 0.025, 0.014, 0.014), (wrist + fingers * 0.075 + thumb * 0.055, 0.012, 0.012)], skin, sides=6)
    return wrist


def leg(clay, hip, foot, hint, cloth, shoe, toes=(1, 0, 0), thick=1.0, bare=False, wide=1.0):
    """`foot` is the ankle, 8 cm above the sole."""
    knee, ankle = joint(hip, foot, THIGH, SHIN, hint)
    hip = Vector(hip)
    if bare:
        path = [(hip, 0.085), (hip.lerp(knee, 0.4), 0.074), (hip.lerp(knee, 0.85), 0.053), (knee, 0.054), (knee.lerp(ankle, 0.3), 0.055), (knee.lerp(ankle, 0.75), 0.037), (ankle, 0.034)]
    else:
        path = [(hip, 0.093), (hip.lerp(knee, 0.4), 0.087), (hip.lerp(knee, 0.85), 0.071), (knee, 0.069), (knee.lerp(ankle, 0.35), 0.068 * wide), (knee.lerp(ankle, 0.8), 0.062 * wide), (ankle.lerp(knee, 0.02), 0.063 * wide)]
    limb(clay, [(p, r * thick, r * thick) for p, r in path], cloth, sides=12)
    toes = Vector(toes).normalized()
    heel = ankle - toes * 0.055 - Vector((0, 0, 0.04))
    tip = ankle + toes * 0.175 - Vector((0, 0, 0.052)) * (1 if abs(toes.z) < 0.3 else 0)
    limb(clay, [(heel, 0.03, 0.03), (heel + toes * 0.02, 0.037, 0.038), (ankle + toes * 0.05 - Vector((0, 0, 0.038)), 0.041, 0.04), (ankle + toes * 0.12 - Vector((0, 0, 0.048)), 0.048, 0.03), (tip, 0.03, 0.02)], shoe, sides=10)
    return knee


class Head:
    """A head centred on a point, turned with `yaw` to the left and `pitch` upwards. Its own axes face +x."""

    def __init__(self, clay, middle, yaw=0, pitch=0, roll=0, size=1.0):
        turn = Matrix.Rotation(radians(yaw), 4, "Z") @ Matrix.Rotation(radians(-pitch), 4, "Y") @ Matrix.Rotation(radians(roll), 4, "X")
        self.frame = Matrix.Translation(Vector(middle)) @ turn @ Matrix.Scale(size, 4)
        self.clay = type(clay)(clay.faces, clay.frame @ self.frame)

    def face(self, skin, neck=None, strong=1.0):
        """Skull, jaw, nose, brow, lips and ears."""
        c = self.clay
        ellipsoid(c, (-0.008, 0, 0.03), (0.093, 0.074, 0.088), skin, rings=10, sides=14)
        ellipsoid(c, (0.022, 0, -0.03), (0.066, 0.061, 0.085), skin, rings=10, sides=12)
        ellipsoid(c, (0.055, 0, -0.092), (0.028, 0.032 * strong, 0.021), skin, rings=6, sides=8)
        limb(c, [((0.082, 0, 0.026), 0.009, 0.01), ((0.1, 0, -0.008), 0.012, 0.014), ((0.109, 0, -0.026), 0.018, 0.014), ((0.09, 0, -0.038), 0.015, 0.009)], skin, sides=8, up=(1, 0, 0))
        ellipsoid(c, (0.079, 0, -0.058), (0.018, 0.027, 0.009), skin, rings=5, sides=8)
        ellipsoid(c, (0.074, 0, -0.074), (0.018, 0.022, 0.009), skin, rings=5, sides=8)
        for side in (-1, 1):
            limb(c, [((0.086, side * 0.012, 0.034), 0.009, 0.013), ((0.085, side * 0.035, 0.039), 0.009, 0.014), ((0.062, side * 0.06, 0.031), 0.008, 0.011)], skin, sides=6)
            ellipsoid(c, (0.069, side * 0.031, 0.01), (0.013, 0.015, 0.009), skin, rings=5, sides=8)
            ellipsoid(c, (0.058, side * 0.043, -0.021), (0.022, 0.021, 0.018), skin, rings=5, sides=8)
            ellipsoid(c, (-0.004, side * 0.078, -0.004), (0.02, 0.01, 0.031), skin, rings=6, sides=8)
        if neck:
            down = self.clay.frame.inverted() @ (self._outer() @ Vector(neck))
            limb(c, [(down, 0.062 * strong, 0.062), ((-0.008, 0, -0.1), 0.053 * strong, 0.055), ((-0.012, 0, -0.03), 0.05, 0.052)], skin, sides=12, up=(1, 0, 0))

    def _outer(self):
        return self.clay.frame @ self.frame.inverted()

    def hair(self, color, back=0.0, volume=1.0):
        """Short hair. `back` makes it reach down the neck."""
        c = self.clay
        ellipsoid(c, (-0.022, 0, 0.045), (0.091 * volume, 0.081 * volume, 0.084 * volume), color, rings=10, sides=14)
        ellipsoid(c, (0.036, 0, 0.092), (0.045, 0.058, 0.027), color, rings=6, sides=10)
        ellipsoid(c, (-0.05, 0, -0.01 - back * 0.4), (0.056, 0.072, 0.06 + back * 0.5), color, rings=8, sides=12)
        for side in (-1, 1):
            ellipsoid(c, (0.015, side * 0.067, 0.03), (0.028, 0.013, 0.035), color, rings=6, sides=8)

    def beard(self, color, length=0.06, tip=0.3):
        """From a short beard to one that reaches the chest."""
        c = self.clay
        for side in (-1, 1):
            limb(c, [((0.0, side * 0.069, -0.02), 0.012, 0.022), ((0.022, side * 0.06, -0.07), 0.016, 0.028), ((0.05, side * 0.03, -0.1), 0.02, 0.026)], color, sides=8)
        limb(c, [((0.055, 0, -0.082), 0.044, 0.03), ((0.066, 0, -0.1 - length * 0.4), 0.046, 0.032), ((0.06, 0, -0.1 - length), 0.052 * tip, 0.02)], color, sides=10, up=(1, 0, 0))
        for i in range(-2, 3):
            limb(c, [((0.088, i * 0.016, -0.085), 0.006, 0.006), ((0.097 - abs(i) * 0.006, i * 0.015, -0.1 - length * 0.45), 0.007, 0.007), ((0.075, i * 0.01 * tip * 2, -0.1 - length * 0.98), 0.006, 0.006)], color, sides=6)
        self.moustache(color)

    def moustache(self, color):
        for side in (-1, 1):
            limb(self.clay, [((0.095, 0, -0.047), 0.01, 0.01), ((0.087, side * 0.022, -0.053), 0.011, 0.012), ((0.066, side * 0.046, -0.072), 0.006, 0.007)], color, sides=6)

    def hat(self, color, crown=0.1, brim=0.15, tilt=0.0, pinch=True):
        """A felt hat with a brim."""
        c = self.clay
        c = type(c)(c.faces, c.frame @ Matrix.Translation((-0.01, 0, 0.068)) @ Matrix.Rotation(radians(tilt), 4, "Y"))
        limb(c, [((0, 0, -0.008), brim, brim * 1.12), ((0, 0, 0.002), brim * 1.02, brim * 1.14), ((0, 0, 0.012), brim * 0.96, brim * 1.08)], color, sides=20, up=(1, 0, 0))
        top = 0.062 if pinch else 0.074
        limb(c, [((0, 0, 0), 0.086, 0.104), ((0, 0, crown * 0.5), 0.082, 0.1), ((0, 0, crown * 0.92), top, top * 1.25), ((0, 0, crown), top * 0.7, top)], color, sides=16, up=(1, 0, 0))

    def glasses(self, model, color, radius=0.026):
        """Drawn on the finished model because the wire is thinner than the grain of the clay."""
        from shapes.limbs import pipe, torus

        fine = type(model)(model.faces, model.frame @ self.frame)
        for side in (-1, 1):
            torus(fine, (0.094, side * 0.032, 0.012), radius, 0.003, color, axis="x", sides=12, tube=4)
            pipe(fine, [(0.092, side * 0.057, 0.015), (0.0, side * 0.084, 0.016)], 0.0028, color, sides=4)
        pipe(fine, [(0.097, -0.007, 0.016), (0.097, 0.007, 0.016)], 0.003, color, sides=4)
