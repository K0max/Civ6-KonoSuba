"""Map unique districts to assets supplied by the player's base game."""

from xml.etree.ElementTree import Element
from xml.etree.ElementTree import SubElement as sub

from .content.builder import guild, temple


def collection(parent, name):
    node = sub(parent, "Element")
    sub(node, "m_CollectionName", text=name)
    sub(node, "m_ReplaceMergedCollectionElements").text = "false"
    return node


def entry(parent, name):
    node = sub(parent, "Element")
    values = sub(sub(node, "m_Fields"), "m_Values")
    children = sub(node, "m_ChildCollections")
    sub(node, "m_Name", text=name)
    sub(node, "m_AppendMergedParameterCollections").text = "false"
    return values, children


def reference(values, param, template, target):
    ref = sub(values, "Element", {"class": "AssetObjects..ArtDefReferenceValue"})
    sub(ref, "m_ElementName", text=target)
    sub(ref, "m_RootCollectionName", text="BuildStates" if param == "State" else "Districts")
    sub(ref, "m_ArtDefPath", text=template + ".artdef")
    sub(ref, "m_CollectionIsLocked").text = "false" if param == "XrefName" else "true"
    sub(ref, "m_TemplateName", text=template)
    sub(ref, "m_ParamName", text=param)


def district_art(mod_id):
    art = Element("AssetObjects..ArtDefSet")
    version = sub(art, "m_Version")
    for key, number in zip(("major", "minor", "build", "revision"), ("4", "0", "399", "747")):
        sub(version, key).text = number
    sub(art, "m_TemplateName", text="Districts")
    districts = collection(sub(art, "m_RootCollections"), "District")
    for unique, base, sprite in (
        (guild, "DISTRICT_ENCAMPMENT", "Encampment"),
        ("DISTRICT_AXEL_TAVERN", "DISTRICT_ENTERTAINMENT_COMPLEX", "EntertainmentComplex"),
        (temple, "DISTRICT_HOLY_SITE", "HolySite"),
    ):
        _, children = entry(districts, unique)
        landmark, _ = entry(collection(children, "Landmark"), "Landmark1")
        reference(landmark, "Xref", "Landmarks", base)
        strategic = collection(children, "StrategicView")
        for i, state in enumerate(("Completed", "Pillaged", "UnderConstruction"), 1):
            values, _ = entry(strategic, f"StrategicView{i:03}")
            name = sprite if state == "Completed" else sprite + "_" + state
            reference(values, "XrefName", "StrategicView", name)
            reference(values, "State", "Districts", state)

    dep = Element("AssetObjects..GameDependencyData")
    mod = sub(dep, "ID")
    sub(mod, "name", text="KS_Districts")
    sub(mod, "id", text=mod_id)
    game = sub(sub(dep, "RequiredGameArtIDs"), "Element")
    sub(game, "name", text="Civ6")
    sub(game, "id", text="cb2f71b7-843e-4af3-9ca7-992acda9c195")
    systems = sub(dep, "SystemDependencies")
    for name in (
        "Landmarks",
        "StrategicView_Sprite",
        "StrategicView_Route",
        "VFX",
        "WorldView_Translate",
        "StrategicView_Translate",
        "Audio",
    ):
        system = sub(systems, "Element")
        sub(system, "ConsumerName", text=name)
        sub(sub(system, "ArtDefDependencyPaths"), "Element", text="Districts.artdef")
        sub(system, "LibraryDependencies")
        sub(system, "LoadsLibraries").text = "false"
    district = sub(sub(dep, "ArtDefDependencies"), "Element")
    sub(district, "ArtDefPath", text="Districts.artdef")
    paths = sub(district, "ArtDefDependencyPaths")
    for name in ("Landmarks", "StrategicView", "Districts"):
        sub(paths, "Element", text=name + ".artdef")
    sub(dep, "LibraryDependencies")
    return dep, art
