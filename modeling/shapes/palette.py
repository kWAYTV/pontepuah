"""Colours shared by the models, written as sRGB and stored as linear."""


def srgb(code):
    channels = (int(code[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)


GRANITE = srgb("ab9b81")
GRANITE_LIGHT = srgb("c4b69b")
GRANITE_DARK = srgb("857865")
PLASTER = srgb("ece8de")
TERRACOTTA = srgb("9c614c")
OPENING = srgb("1d1c1c")
GLASS = srgb("36454f")
WOOD = srgb("4e3526")
IRON = srgb("1b1d1f")
CONCRETE = srgb("a5a39c")
GRASS = srgb("4f8a3c")
WHITE = srgb("ffffff")
