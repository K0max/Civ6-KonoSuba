"""Procedural spell layers for the in-game WorldAnchor."""

from functools import lru_cache
from math import cos, hypot, pi, sin
from random import Random
from xml.etree import ElementTree as E

from PIL import Image, ImageChops, ImageDraw, ImageFilter


def fireball():
    # Octaves of seeded noise give the expanding flame front a ragged edge.
    rng = Random(761)
    heat = Image.new("L", (256, 256))
    for side, strength in ((6, 88), (12, 48), (24, 33), (48, 17), (96, 9)):
        noise = Image.new("L", (side, side))
        noise.putdata([rng.randrange(strength) for _ in range(side * side)])
        heat = ImageChops.add(heat, noise.resize(heat.size, Image.Resampling.BICUBIC))
    pixels = []
    for y in range(256):
        for x in range(256):
            r = hypot(x - 128, y - 128) / 128
            v = max(0, min(1, 1.5 - 2 * r + heat.getpixel((x, y)) / 120 - 0.8))
            pixels.append(
                (255, round(28 + 227 * v), round(9 + 246 * v**3), round(255 * min(1, v * 6)))
            )
    fire = Image.new("RGBA", heat.size)
    fire.putdata(pixels)
    return fire


@lru_cache(maxsize=1)
def spell_layers():
    size = 512
    ink = Image.new("RGBA", (size, size))
    pen = ImageDraw.Draw(ink)

    def point(radius, angle):
        return (256 + radius * cos(angle), 256 + radius * sin(angle))

    gold = "#fff4ad"
    amber = "#ff9537"
    for radius, width in [(239, 2), (232, 5), (201, 2), (194, 2), (112, 4), (99, 2), (52, 3)]:
        pen.ellipse(
            (256 - radius, 256 - radius, 256 + radius, 256 + radius), outline=gold, width=width
        )
    for i in range(72):
        a = pi * i / 36
        pen.line([point(204, a), point(228, a + 0.028), point(216, a - 0.02)], amber, 3)
        if i % 6 == 0:
            pen.line(
                [
                    point(244, a),
                    point(216, a + 0.058),
                    point(184, a),
                    point(216, a - 0.058),
                    point(244, a),
                ],
                gold,
                4,
            )
            pen.line([point(100, a - 0.27), point(192, a), point(100, a + 0.27)], gold, 3)
            pen.line([point(59, a), point(94, a + 0.13)], amber, 4)
    for i in range(3):
        pen.line([point(192, i * pi / 6 + j * pi / 2) for j in range(5)], amber, 2)
    pen.polygon([point(48 if i % 2 == 0 else 14, i * pi / 6) for i in range(12)], gold)
    sigil = Image.new("RGBA", ink.size)
    for blur in (12, 4):
        aura = Image.new("RGBA", ink.size, "#ff2700")
        aura.putalpha(
            ink.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda a: a * 3)
        )
        sigil.alpha_composite(aura)
    sigil.alpha_composite(ink)

    glow = Image.new("RGBA", (256, 256))
    ring = Image.new("RGBA", glow.size)
    for r in range(128, 0, -1):
        t = r / 128
        box = (128 - r, 128 - r, 127 + r, 127 + r)
        color = (
            255,
            int(45 + 210 * (1 - t) ** 2),
            int(12 + 243 * (1 - t) ** 5),
            round(255 * (1 - t * t) ** 4),
        )
        ImageDraw.Draw(glow).ellipse(box, color)
        edge = max(0, 1 - abs(t - 0.875) * 9)
        ImageDraw.Draw(ring).ellipse(
            box, (255, int(80 + 175 * edge), int(24 + 195 * edge**4), int(255 * edge**2))
        )
    beam = Image.new("RGBA", (128, 256))
    pen = ImageDraw.Draw(beam)
    for x in range(128):
        t = abs(x - 63.5) / 64
        core = max(0, 1 - 4 * t)
        pen.line(
            (x, 0, x, 255),
            (255, int(86 + 169 * core**0.4), int(29 + 226 * core), round(255 * (1 - t * t) ** 5)),
        )
    return {"Sigil": sigil, "Glow": glow, "Wave": ring, "Beam": beam, "Fire": fireball()}


def add_spell(out, context):
    from .art import save_dds

    files = []
    for name, image in spell_layers().items():
        filename = f"Textures/Spells/KS_{name}.dds"
        save_dds(image, out / filename)
        files.append(filename)
    anchor = E.SubElement(context, "WorldAnchor", ID="Explosion", Hidden="1")
    layers = [
        ("Ground", "Sigil"),
        ("Crown", "Sigil"),
        *((f"Ember{i}", "Glow") for i in range(1, 19)),
        ("Column", "Beam"),
        ("Star", "Glow"),
        ("Ray", "Glow"),
        ("Shock", "Wave"),
        *((f"Cloud{i}", "Fire") for i in range(1, 10)),
        ("Plume", "Fire"),
        ("Core", "Glow"),
        ("Flash", "Glow"),
    ]
    for key, texture in layers:
        E.SubElement(
            anchor,
            "Image",
            ID=key,
            Anchor="C,C",
            Size="1,1",
            StretchMode="Fill",
            Texture=f"KS_{texture}.dds",
            ConsumeMouse="0",
            Hidden="1",
        )
    return files
