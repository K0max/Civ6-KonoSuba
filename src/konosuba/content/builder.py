"""Game definitions. No filesystem or game access on import."""

from collections import defaultdict
from xml.etree import ElementTree as E

scripts = defaultdict(list)
section = "Civ"


def sql(s):
    scripts[section].append(s + ";")


def quote(x):
    if x is None:
        return "NULL"
    return str(int(x)) if isinstance(x, int) else "'" + x.replace("'", "''") + "'"


def row(t, **fields):
    sql(f"INSERT INTO {t} ({','.join(fields)}) VALUES ({','.join(map(quote, fields.values()))})")


def kind(t, k):
    row("Types", Type=t, Kind="KIND_" + k)


texts = {}
icons = E.Element("GameInfo")
defs = E.SubElement(icons, "IconDefinitions")
colors = E.Element("Database")
palette = E.SubElement(colors, "PlayerColors")


def icon(t, a, i):
    E.SubElement(defs, "Row", Name="ICON_" + t, Atlas="ICON_ATLAS_" + a, Index=str(i))


def loc(t, cn, en):
    texts["LOC_" + t] = (cn, en)
    return "LOC_" + t


def entry(t, cn, en, zh, eng):
    return {"Name": loc(t + "_NAME", cn, en), "Description": loc(t + "_DESCRIPTION", zh, eng)}


def trait(t, *args):
    kind(t, "TRAIT")
    row("Traits", TraitType=t, **entry(t, *args))


def req(key, typ, inverse=0, **kw):
    r = "KS_REQ_" + key
    row("Requirements", RequirementId=r, RequirementType="REQUIREMENT_" + typ, Inverse=inverse)
    for k, v in kw.items():
        row("RequirementArguments", RequirementId=r, Name=k, Value=v)
    return r


def group(key, *rs, anyof=False):
    g = "KS_SET_" + key
    row(
        "RequirementSets",
        RequirementSetId=g,
        RequirementSetType="REQUIREMENTSET_TEST_" + ("ANY" if anyof else "ALL"),
    )
    for r in rs:
        row("RequirementSetRequirements", RequirementSetId=g, RequirementId=r)
    return g


def mod(owner, typ, amount=None, condition=None, **args):
    mid = "KS_" + owner + "_" + typ + "_" + str(len(scripts[section]))
    row(
        "Modifiers",
        ModifierId=mid,
        ModifierType="MODIFIER_" + typ,
        SubjectRequirementSetId=condition,
    )
    if amount is not None:
        args["Amount"] = amount
    for k, v in args.items():
        row("ModifierArguments", ModifierId=mid, Name=k, Value=v)
    table, col = (
        ("GovernorPromotion", "GovernorPromotionType")
        if owner.startswith("GOVERNOR")
        else ("Building", "BuildingType")
        if owner.startswith("BUILDING")
        else ("Trait", "TraitType")
    )
    row(table + "Modifiers", **{col: owner}, ModifierId=mid)
    return mid


def yields(owner, values, percent=False, condition=None):
    single = owner.startswith(("BUILDING", "GOVERNOR"))
    typ = ("SINGLE_CITY_ADJUST_" if single else "PLAYER_CITIES_ADJUST_CITY_") + (
        "CITY_YIELD_MODIFIER"
        if single and percent
        else "YIELD_MODIFIER"
        if percent
        else "YIELD_CHANGE"
    )
    for k, n in values.items():
        mod(owner, typ, n, condition, YieldType="YIELD_" + k)


civ = "CIVILIZATION_AXEL"
base = "TRAIT_CIVILIZATION_WONDERFUL_WORLD"
leaders = ["AQUA", "MEGUMIN", "DARKNESS", "KAZUMA"]
traits = ["TRAIT_KS_" + s for s in leaders]
water, fire, steel, trade = traits
guild = "DISTRICT_ADVENTURERS_GUILD"
temple = "DISTRICT_AXIS_CHURCH"
circle = "BUILDING_EXPLOSION_CIRCLE"
religions = ["RELIGION_AXIS_CHURCH", "RELIGION_ERIS_CHURCH"]
cc = "DISTRICT_CITY_CENTER"


def bonus(t, values):
    for token in values.split():
        k, v = token.split(":")
        if k in ("L", "A", "D", "W", "P"):
            mod(
                t,
                {
                    "L": "SINGLE_CITY_ADJUST_IDENTITY_PER_TURN",
                    "A": "SINGLE_CITY_ADJUST_CITY_AMENITIES_FROM_GREAT_PEOPLE",
                    "D": "PLAYER_CITIES_ADJUST_INNER_DEFENSE",
                    "W": "KS_WONDERS",
                    "P": "KS_PROJECTS",
                }[k],
                int(v),
            )
        else:
            yields(t, {k.strip("%"): int(v)}, "%" in k)


def item_trait(item, owner):
    """Keep the primary ability visible in Civ6Common's unique-trait filter."""
    key = "TRAIT_KS_" + item
    kind(key, "TRAIT")
    row(
        "Traits",
        TraitType=key,
        Name="LOC_" + item + "_NAME",
        Description="LOC_" + item + "_DESCRIPTION",
    )
    if owner == base:
        row("CivilizationTraits", CivilizationType=civ, TraitType=key)
    else:
        row("LeaderTraits", LeaderType="LEADER_" + leaders[traits.index(owner)], TraitType=key)
    return key
