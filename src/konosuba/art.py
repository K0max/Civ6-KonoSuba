"""Build local BC3 resources from a user-supplied image set."""

import io
import re
import struct
from math import cos, pi, sin
from xml.etree import ElementTree as E

from PIL import Image, ImageDraw, ImageOps

SIZES = (270, 256, 128, 100, 95, 80, 64, 50, 45, 32, 22, 24, 30, 36, 38, 44, 48, 55)
# Coordinates in the supplied 367 x 669 PNGs, scaled for larger replacements.
LEADERS = {
    "aqua": ("AQUA", 179, 121, 201),
    "megumin": ("MEGUMIN", 171, 175, 237),
    "darkness": ("DARKNESS", 225, 107, 209),
    "kazuma": ("KAZUMA", 184, 111, 176),
}
GOVS = {
    "wiz": ("WIZ", 179, 115, 200),
    "vanir": ("VANIR", 188, 78, 156),
    "iris": ("IRIS", 202, 158, 188),
    "yunyun": ("YUNYUN", 184, 149, 181),
    "chris": ("CHRIS", 180, 149, 173),
    "luna": ("LUNA", 178, 130, 170),
}
ATLAS = "ICON_ATLAS_AXEL"
GOLD = "#ffdf92"


def is_pot(n):
    return n > 0 and (n & (n - 1)) == 0


def bc3_bytes(width, height):
    return ((width + 3) // 4) * ((height + 3) // 4) * 16


def save_dds(im, path):
    """Store DX12-safe single-level DDS: DXT5 for power-of-two, RGBA32 for NPOT."""
    path.parent.mkdir(parents=True, exist_ok=True)
    im = im.convert("RGBA")
    w, h = im.size
    if is_pot(w) and is_pot(h) and w >= 4 and h >= 4:
        stream = io.BytesIO()
        im.save(stream, format="DDS", pixel_format="DXT5")
        raw = stream.getvalue()
        if len(raw) != 128 + bc3_bytes(w, h):
            raise ValueError(path)
        header = bytearray(raw[:128])
        # DDSD_CAPS | HEIGHT | WIDTH | PIXELFORMAT | LINEARSIZE, single mip (DX12 safe).
        struct.pack_into("<6I", header, 8, 0x81007, h, w, bc3_bytes(w, h), 0, 1)
        struct.pack_into("<5I", header, 88, 0, 0, 0, 0, 0)
        struct.pack_into("<I", header, 108, 0x1000)
        path.write_bytes(bytes(header) + raw[128:])
    else:
        # Uncompressed 32-bit R8G8B8A8, single mip (matches Civ6 UI DDS expectations on DX12).
        header = bytearray(128)
        header[:4] = b"DDS "
        struct.pack_into("<I", header, 4, 124)
        struct.pack_into("<6I", header, 8, 0x21007, h, w, 0, 1, 1)
        struct.pack_into("<2I", header, 76, 32, 0x41)
        struct.pack_into("<5I", header, 88, 32, 0x000000FF, 0x0000FF00, 0x00FF0000, 0xFF000000)
        struct.pack_into("<I", header, 108, 0x1000)
        path.write_bytes(bytes(header) + im.tobytes("raw", "RGBA"))
    verify_dds(path, (w, h))


def verify_dds(path, size):
    w, h = size
    with path.open("rb") as f:
        header = f.read(128)
    if len(header) != 128 or header[:4] != b"DDS ":
        raise ValueError(path)
    if is_pot(w) and is_pot(h) and w >= 4 and h >= 4:
        if (
            header[84:88] != b"DXT5"
            or struct.unpack_from("<I", header, 28)[0] != 1
            or struct.unpack_from("<I", header, 20)[0] != bc3_bytes(w, h)
            or path.stat().st_size != 128 + bc3_bytes(w, h)
        ):
            raise ValueError(path)
    else:
        if (
            struct.unpack_from("<I", header, 80)[0] != 0x41
            or struct.unpack_from("<I", header, 28)[0] != 1
            or path.stat().st_size != 128 + w * h * 4
        ):
            raise ValueError(path)
    with Image.open(path) as im:
        im.load()
        if im.size != size or im.mode != "RGBA" or im.getextrema()[3] != (0, 255):
            raise ValueError(path)


def badge(color):
    im = Image.new("RGBA", (256, 256))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 251, 251), fill=color, outline=GOLD, width=7)
    return im


def symbol(key):
    im = badge("#133953" if key not in ("CHOMUSUKE", "CIRCLE", "GEAR", "MASK") else "#632c44")
    d = ImageDraw.Draw(im)

    def star(x, y, r, n=4):
        d.polygon(
            [
                (
                    x + cos(pi * i / n) * (r if i % 2 == 0 else r * 0.33),
                    y + sin(pi * i / n) * (r if i % 2 == 0 else r * 0.33),
                )
                for i in range(n * 2)
            ],
            fill=GOLD,
        )

    match key:
        case "CIV":
            star(128, 103, 74)
            for y in (165, 190):
                d.line([(58, y - 11), (128, y + 7), (198, y - 11)], fill=GOLD, width=12)
        case "GUARD":
            d.polygon(
                [(55, 70), (129, 46), (201, 70), (185, 163), (128, 214), (71, 163)], fill=GOLD
            )
            d.line([(128, 72), (128, 174)], fill="#133953", width=15)
            d.line([(89, 107), (167, 107)], fill="#133953", width=15)
        case "MARKSMAN":
            d.arc((22, 44, 174, 212), -90, 90, fill=GOLD, width=15)
            d.line((95, 48, 95, 208), fill=GOLD, width=6)
            d.line((46, 128, 205, 128), fill=GOLD, width=10)
            d.polygon([(190, 100), (225, 128), (190, 156)], fill=GOLD)
        case "CHOMUSUKE":
            d.polygon(
                [(56, 55), (105, 90), (151, 90), (200, 55), (194, 166), (128, 207), (62, 166)],
                fill=GOLD,
            )
            for x in (96, 160):
                d.ellipse((x - 9, 118, x + 9, 148), fill="#632c44")
        case "SOAP":
            d.rounded_rectangle((48, 113, 208, 181), 22, fill=GOLD)
            for x, y, r in [(90, 80, 16), (143, 66, 22), (187, 90, 10)]:
                d.ellipse((x - r, y - r, x + r, y + r), outline=GOLD, width=7)
        case "SWORD":
            d.polygon([(128, 29), (148, 65), (139, 157), (117, 157), (108, 65)], fill=GOLD)
            d.line((76, 157, 180, 157), fill=GOLD, width=14)
            d.line((128, 159, 128, 215), fill=GOLD, width=17)
        case "MASK":
            d.polygon(
                [(43, 75), (128, 99), (213, 75), (199, 156), (128, 189), (57, 156)], fill=GOLD
            )
            for x in (92, 164):
                d.ellipse((x - 21, 113, x + 21, 138), fill="#632c44")
        case "TOKEN":
            d.polygon(
                [(72, 93), (128, 54), (184, 93), (169, 172), (128, 209), (87, 172)],
                outline=GOLD,
                width=12,
            )
            star(128, 128, 34)
        case _:
            d.ellipse((52, 52, 204, 204), outline=GOLD, width=12)
            if key == "LENS":
                d.line((176, 176, 211, 211), fill=GOLD, width=22)
            star(
                128,
                128,
                96 if key != "LENS" else 48,
                12 if key == "GEAR" else 6 if key == "CIRCLE" else 4,
            )
    return im


def make_art(out, source, moment_images):
    # LargeIllustration in HistoricMoments.xml is 456 x 332 in both views.
    for key, path in moment_images.items():
        with Image.open(path) as image:
            figure = image.convert("RGBA")
        figure = ImageOps.contain(
            figure.crop(figure.getbbox()), (436, 312), Image.Resampling.LANCZOS
        )
        banner = Image.new("RGBA", (456, 332))
        banner.alpha_composite(figure, ((456 - figure.width) // 2, (332 - figure.height) // 2))
        save_dds(banner, out / "Textures/Moments" / f"KS_Moment_{key}.dds")

    tiles = []
    mapping = {}
    leaders = {}

    def put(im, *keys):
        for k in keys:
            file = source / "icons" / ("ICON_" + k + ".png")
            if file.is_file():
                im = ImageOps.fit(Image.open(file).convert("RGBA"), (256, 256))
                break
        for k in keys:
            mapping["ICON_" + k] = len(tiles)
        tiles.append(im)

    for group, entries in [("leaders", LEADERS), ("governors", GOVS)]:
        for name, (code, x, y, n) in entries.items():
            im = Image.open(source / group / (name + ".png")).convert("RGBA")
            if group == "leaders":
                stem = "FALLBACK_NEUTRAL_" + name.upper()
                leaders["LEADER_" + code] = stem
                # The setup panel samples a tall strip starting at (10, 50).
                # A square texture is clipped on the right by UniformToFill.
                trimmed = im.crop(im.getbbox())
                panel = Image.new("RGBA", (512, 1024))
                figure = ImageOps.contain(trimmed, (448, 900), Image.Resampling.LANCZOS)
                panel.alpha_composite(figure, ((512 - figure.width) // 2, 984 - figure.height))
                save_dds(panel, out / "Textures/Leaders" / f"KS_Setup_{code}.dds")
                # The results screen uses natural texture dimensions at the right of the text.
                compact = Image.new("RGBA", (512, 720))
                result = ImageOps.contain(trimmed, (424, 680), Image.Resampling.LANCZOS)
                compact.alpha_composite(
                    result, ((512 - result.width) // 2, (720 - result.height) // 2)
                )
                save_dds(compact, out / "Textures/Leaders" / f"KS_Result_{code}.dds")
                full = Image.new("RGBA", (1024, 1024))
                body = ImageOps.contain(trimmed, (980, 996), Image.Resampling.LANCZOS)
                full.alpha_composite(body, ((1024 - body.width) // 2, 1024 - body.height))
                save_dds(full, out / "Textures/Leaders" / (stem + ".dds"))
            else:
                # Match the portrait and promotion panel dimensions. Center the face
                # in the upper third and leave room for hats and hair.
                width = max(244, round(n * 1.6))
                top = max(0, round(y - width * 0.36))
                left = round(x - width / 2)
                bust = im.crop((left, top, left + width, top + width))
                for suffix, size in [("Normal", 208), ("Selected", 340)]:
                    save_dds(
                        bust.resize((size, size), Image.Resampling.LANCZOS),
                        out / f"Textures/Governors/KS_{code}_{suffix}.dds",
                    )
            face = im.crop(
                tuple(
                    round(v * scale)
                    for v, scale in zip(
                        (x - n / 2, y - n / 2, x + n / 2, y + n / 2),
                        (im.width / 367, im.height / 669) * 2,
                    )
                )
            )
            tile = badge("#20435a")
            tile.alpha_composite(face.resize((256, 256), Image.Resampling.LANCZOS))
            tile.putalpha(badge("#20435a").getchannel("A"))
            prefix = "LEADER_" if group == "leaders" else "GOVERNOR_"
            put(tile, prefix + code)
    # TextureBar uses separate layers for the arriving and established governor.
    for code, *_ in GOVS.values():
        key = "GOVERNOR_" + code
        face = tiles[mapping["ICON_" + key]]
        mapping["ICON_" + key + "_FILL"] = mapping["ICON_" + key]
        mapping["ICON_" + key + "_PROMOTION"] = mapping["ICON_" + key]
        slot = ImageOps.colorize(ImageOps.grayscale(face), "#132237", "#afc4d5").convert("RGBA")
        slot.putalpha(face.getchannel("A"))
        put(slot, key + "_SLOT")
    put(symbol("CIV"), "CIVILIZATION_AXEL")
    for key, alias in [
        ("CHOMUSUKE", "CHOMUSUKE"),
        ("GUARD", "CRUSADER_DARKNESS"),
        ("MARKSMAN", "AXEL_THIEF"),
        ("CIRCLE", "CRIMSON_MAGE"),
    ]:
        put(
            symbol(key),
            "UNIT_" + alias,
            "UNIT_" + alias + "_PORTRAIT",
        )
    for stage in ("SKIRMISHER", "RANGER", "SPEC_OPS"):
        for suffix in ("", "_PORTRAIT"):
            mapping[f"ICON_UNIT_AXEL_THIEF_{stage}{suffix}"] = mapping[
                "ICON_UNIT_AXEL_THIEF" + suffix
            ]
    for tier in ("I", "II"):
        for suffix in ("", "_PORTRAIT"):
            mapping[f"ICON_UNIT_CRIMSON_MAGE_{tier}{suffix}"] = mapping[
                "ICON_UNIT_CRIMSON_MAGE" + suffix
            ]
    put(symbol("CIRCLE"), "BUILDING_EXPLOSION_CIRCLE")
    circle_index = mapping["ICON_BUILDING_EXPLOSION_CIRCLE"]
    mapping["ICON_RESOURCE_KS_MANA"] = circle_index
    mapping["RESOURCE_KS_MANA"] = circle_index
    for k, alias in zip(
        ["SOAP", "SWORD", "LENS", "TOKEN", "GEAR", "MASK"],
        [
            "AXIS_SOAP",
            "CHUNCHUNMARU",
            "MEGUMIN_EYEPATCH",
            "CHRIS_PANTIES",
            "WIZ_JUNK",
            "VANIR_MASK",
        ],
    ):
        put(symbol(k), "RELIC_" + alias, "BUILDING_KS_RELIC_" + alias)
    for k in sorted(
        set(
            re.findall(
                r"'(BUILDING_KS_[A-Z0-9_]+)'", (out / "KS_Relics.sql").read_text(encoding="utf8")
            )
        )
    ):
        mapping.setdefault("ICON_" + k, mapping["ICON_CIVILIZATION_AXEL"])
    # UnitPanel uses 95px portraits. Frame the supplied Cecily bust in the unit badge.
    cecily = Image.open(source / "great_people/cecily.png").convert("RGBA")
    face = cecily.crop((88, 0, 348, 260)).resize((256, 256), Image.Resampling.LANCZOS)
    portrait = badge("#142f4c")
    mask = portrait.getchannel("A")
    portrait.alpha_composite(face)
    portrait.putalpha(mask)
    put(portrait, "KS_CECILY_PORTRAIT")
    # Pack the two recolored symbols as separate definitions before collecting raw references.
    sheet = Image.open(source / "icons/KS_Religions.png").convert("RGBA")
    for i, code in enumerate(("AXIS", "ERIS")):
        mapping[f"ICON_RELIGION_{code}_CHURCH"] = len(tiles)
        tiles.append(
            sheet.crop((i * sheet.width // 2, 0, (i + 1) * sheet.width // 2, sheet.height))
        )
    for file in sorted((source / "icons").glob("ICON_*.png")):
        if file.stem not in mapping:
            put(None, file.stem[5:])
    root = E.Element("GameInfo")
    atlases = E.SubElement(root, "IconTextureAtlases")
    defs = E.SubElement(root, "IconDefinitions")
    for item in E.parse(out / "KS_Icons.xml").findall("./IconDefinitions/Row"):
        if item.get("Name") not in mapping:
            defs.append(item)
    for key, index in mapping.items():
        E.SubElement(defs, "Row", Name=key, Atlas=ATLAS, Index=str(index))
    names = []
    for size in SIZES:
        rows = ((len(tiles) + 15) // 16) * 4
        atlas = Image.new("RGBA", (size * 4, size * rows))
        for i, tile in enumerate(tiles):
            # Center a 32 px badge in the standard 38 px building cell.
            width = 32 if i == circle_index and size == 38 else size
            inset = (size - width) // 2
            atlas.paste(
                tile.resize((width, width), Image.Resampling.LANCZOS),
                (i % 4 * size + inset, i // 4 * size + inset),
            )
        stem = f"Axel_Icons_{size}"
        names.append(stem)
        save_dds(atlas, out / "Textures/Icons" / (stem + ".dds"))
        E.SubElement(
            atlases,
            "Row",
            Name=ATLAS,
            IconSize=str(size),
            Baseline="6" if size == 22 else "0",
            IconsPerRow="4",
            IconsPerColumn=str(rows),
            Filename=stem + ".dds",
        )
    (out / "KS_Icons.xml").unlink()
    xml(out / "Axel_Icons.xml", root)
    skeletons(out, leaders, names)
    return [p.relative_to(out).as_posix() for p in sorted((out / "Textures").rglob("*.dds"))] + [
        "ArtDefs/FallbackLeaders.artdef",
        "XLPs/LeaderFallbacks.xlp",
        "XLPs/UI_Icons.xlp",
    ]


def xml(path, node):
    path.parent.mkdir(parents=True, exist_ok=True)
    E.indent(node)
    E.ElementTree(node).write(path, encoding="utf-8", xml_declaration=True)


def skeletons(out, leaders, names):
    def doc(typ, version):
        root = E.Element("AssetObjects.." + typ)
        v = E.SubElement(root, "m_Version")
        for k, x in zip(("major", "minor", "build", "revision"), version):
            E.SubElement(v, k).text = str(x)
        return root

    def field(parent, name, value):
        E.SubElement(parent, "m_" + name, text=value)

    for package, cls, entries in [
        ("LeaderFallbacks", "LeaderFallback", leaders.values()),
        ("UI_Icons", "UITexture", names),
    ]:
        x = doc("XLP", (4, 0, 410, 536))
        field(x, "ClassName", cls)
        field(x, "PackageName", package)
        collection = E.SubElement(x, "m_Entries")
        for stem in entries:
            e = E.SubElement(collection, "Element")
            field(e, "EntryID", stem)
            field(e, "ObjectName", stem)
        E.SubElement(E.SubElement(x, "m_AllowedPlatforms"), "Element").text = "WINDOWS"
        xml(out / "XLPs" / (package + ".xlp"), x)
    art = doc("ArtDefSet", (3, 0, 210, 682))
    field(art, "TemplateName", "LeaderFallback")

    def collection(parent, name):
        e = E.SubElement(parent, "Element")
        field(e, "CollectionName", name)
        E.SubElement(e, "m_ReplaceMergedCollectionElements").text = "false"
        return e

    group = collection(E.SubElement(art, "m_RootCollections"), "Leaders")
    for leader, stem in leaders.items():
        e = E.SubElement(group, "Element")
        E.SubElement(E.SubElement(e, "m_Fields"), "m_Values")
        anim = E.SubElement(
            collection(E.SubElement(e, "m_ChildCollections"), "Animations"), "Element"
        )
        values = E.SubElement(E.SubElement(anim, "m_Fields"), "m_Values")
        ref = E.SubElement(values, "Element", {"class": "AssetObjects..BLPEntryValue"})
        for k, v in {
            "EntryName": stem,
            "XLPClass": "LeaderFallback",
            "XLPPath": "LeaderFallbacks.xlp",
            "BLPPackage": "LeaderFallbacks",
            "LibraryName": "LeaderFallback",
            "ParamName": "BLP Entry",
        }.items():
            field(ref, k, v)
        E.SubElement(anim, "m_ChildCollections")
        for obj, name in [(anim, "DEFAULT"), (e, leader)]:
            field(obj, "Name", name)
            E.SubElement(obj, "m_AppendMergedParameterCollections").text = "false"
    xml(out / "ArtDefs/FallbackLeaders.artdef", art)
