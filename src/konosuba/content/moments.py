"""HistoricMoments.lua looks up an illustration by category, data type and object ID."""

# Use existing game textures by reference when no dedicated illustration is supplied.
fallbacks = {
    "DISTRICT_ADVENTURERS_GUILD": "DISTRICT_HANSA",
    "DISTRICT_AXEL_TAVERN": "DISTRICT_STREET_CARNIVAL",
    "DISTRICT_AXIS_CHURCH": "DISTRICT_LAVRA",
    "BUILDING_EXPLOSION_CIRCLE": "BUILDING_MADRASA",
    "BUILDING_KAZUMA_MANSION": "BUILDING_QUEENS_BIBLIOTHEQUE",
    "IMPROVEMENT_SUCCUBUS_CAFE": "IMPROVEMENT_CHATEAU",
    "UNIT_AXEL_THIEF": "UNIT_INCA_WARAKAQ",
    "UNIT_AXEL_THIEF_SKIRMISHER": "UNIT_INCA_WARAKAQ",
    "UNIT_AXEL_THIEF_RANGER": "UNIT_INCA_WARAKAQ",
    "UNIT_AXEL_THIEF_SPEC_OPS": "UNIT_INCA_WARAKAQ",
    "UNIT_CRIMSON_MAGE_I": "UNIT_CHINESE_CROUCHING_TIGER",
    "UNIT_CRIMSON_MAGE_II": "UNIT_CHINESE_CROUCHING_TIGER",
    "UNIT_CRIMSON_MAGE": "UNIT_CHINESE_CROUCHING_TIGER",
    "UNIT_CRUSADER_DARKNESS": "UNIT_FRENCH_GARDE_IMPERIALE",
    "UNIT_CHOMUSUKE": "UNIT_AMERICAN_ROUGH_RIDER",
}


def objects(custom_governors):
    return {
        key: src
        for key, src in fallbacks.items()
        if custom_governors or not key.startswith("GOVERNOR_")
    }


def artwork(source, targets):
    images = {}
    for key in targets:
        kind, name = key.split("_", 1)
        if key.startswith("UNIT_AXEL_THIEF_"):
            name = "AXEL_THIEF"
        if key in ("UNIT_CRIMSON_MAGE_I", "UNIT_CRIMSON_MAGE_II"):
            name = "CRIMSON_MAGE"
        if kind in ("GOVERNOR", "UNIT"):
            path = source / (kind.lower() + "s") / (name.lower() + ".png")
        elif key == "BUILDING_EXPLOSION_CIRCLE":
            path = source / "icons/ICON_BUILDING_EXPLOSION_CIRCLE.png"
        else:
            continue
        if path.is_file():
            images[key] = path
    return images


def illustration(key):
    kind = key.split("_", 1)[0]
    category = kind if kind == "GOVERNOR" else "UNIQUE_" + kind
    return f"MOMENT_ILLUSTRATION_{category}", f"MOMENT_DATA_{kind}"


def statements(targets, images):
    for key, src in targets.items():
        category, kind = illustration(key)
        prefix = "INSERT INTO MomentIllustrations (MomentIllustrationType,MomentDataType,GameDataType,Texture)"
        if key in images:
            yield f"{prefix} VALUES ('{category}','{kind}','{key}','KS_Moment_{key}.dds');"
        else:
            # Ikanda is an Encampment replacement, but requires Rise and Fall.
            sources = f"'{src}'"
            if key == "DISTRICT_ADVENTURERS_GUILD":
                sources += ",'DISTRICT_IKANDA'"
            yield (
                f"{prefix} SELECT MomentIllustrationType,MomentDataType,'{key}',Texture "
                f"FROM MomentIllustrations WHERE GameDataType IN ({sources}) "
                f"AND MomentIllustrationType='{category}' AND MomentDataType='{kind}' ORDER BY GameDataType='{src}' LIMIT 1;"
            )
