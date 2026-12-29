"""Local game discovery and reversible deployment."""

import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import uuid4

GAME = "Sid Meier's Civilization VI"


def data_path():
    if "CIV6_DATA" in os.environ:
        return Path(os.environ["CIV6_DATA"]).resolve()
    if "LOCALAPPDATA" not in os.environ:
        raise RuntimeError("Set CIV6_DATA to the folder containing Cache and Logs")
    return Path(os.environ["LOCALAPPDATA"]) / "Firaxis Games" / GAME


def mods_path():
    if "CIV6_MODS" in os.environ:
        return Path(os.environ["CIV6_MODS"]).resolve()
    if os.name != "nt":
        raise RuntimeError("Set CIV6_MODS to your Mods directory")
    import winreg

    with winreg.OpenKey(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
    ) as key:
        docs = os.path.expandvars(winreg.QueryValueEx(key, "Personal")[0])
    return Path(docs) / "My Games" / GAME / "Mods"


def status():
    """Compare the installed manifest with the actual Civilization VI mod registry, read only."""
    import sqlite3
    from contextlib import closing

    folder = mods_path() / "konosuba"
    info = ET.parse(folder / "konosuba.modinfo")
    expected = {e.text for e in info.findall("./Files/File")}
    path = data_path() / "Mods.sqlite"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        ids = db.execute(
            "SELECT ModRowId FROM Mods WHERE ModId=? COLLATE NOCASE", (info.getroot().get("id"),)
        ).fetchall()
        if len(ids) != 1:
            raise RuntimeError(
                f"Expected one registered mod, found {len(ids)}. Restart the game to scan Mods."
            )
        row = ids[0]
        files = {
            Path(r[0]).as_posix()
            for r in db.execute("SELECT Path FROM ModFiles WHERE ModRowId=?", row)
        }
        if files != expected or any(not (folder / f).is_file() for f in expected):
            raise RuntimeError(
                f"Check installation and restart game. Registry differences: {files ^ expected}"
            )
        print("Registered mod files:", len(files))
        for table, kind, phase in (
            ("Settings", "Setting", "FrontEnd"),
            ("Components", "Component", "InGame"),
        ):
            actual = set(
                db.execute(f"SELECT {kind}Id,{kind}Type FROM {table} WHERE ModRowId=?", row)
            )
            wanted = {(e.get("id"), e.tag) for e in info.find(phase + "Actions")}
            if actual != wanted:
                raise RuntimeError(f"{phase} action mismatch: {actual ^ wanted}")
            print(phase, len(actual))
        setting = db.execute(
            """SELECT Disabled FROM ModGroups JOIN ModGroupItems USING(ModGroupRowId)
            WHERE Selected=1 AND ModRowId=?""",
            row,
        ).fetchone()
        print(
            "Selected mod group:",
            ("disabled" if setting[0] else "enabled") if setting else "no explicit setting",
        )
    logs = data_path() / "Logs"
    modlog = logs / "Modding.log"
    if modlog.exists():
        text = modlog.read_text("utf8", errors="replace")
        last = text.rsplit("Applying Component - KS_InGameUpdateDatabase ", 1)
        if len(last) == 2:
            block = last[1].split("Applying Component -", 1)[0]
            expected_sql = [e.text for e in info.findall("./InGameActions/UpdateDatabase/File")]
            missing = [f for f in expected_sql if f"Loading {f}" not in block]
            if missing or "Error Loading SQL" in block:
                raise RuntimeError(
                    f"Gameplay SQL failed to load. Restart the game after updating. Missing: {missing}"
                )
            print("Gameplay SQL files loaded this session:", len(expected_sql))
        else:
            print("Gameplay data has not loaded this session.")
    log = logs / "Lua.log"
    text = log.read_text("utf8", errors="replace") if log.exists() else ""
    print("Lua load marker:", "found" if "[KonoSuba] loaded" in text else "not found")
    # Don't misreport a previous launch's native crash as a current Lua failure.
    engine = logs / "Engine.log"
    if engine.exists():
        import json

        dumps = data_path() / "dumps"
        for header in sorted(
            dumps.glob("*/header.json"), key=lambda f: f.stat().st_mtime, reverse=True
        ):
            if header.stat().st_mtime < engine.stat().st_mtime:
                break
            saved = header.parent / "Engine.log"
            if not saved.exists():
                continue
            session = next(
                (
                    ln
                    for ln in engine.read_bytes().splitlines()
                    if b"Application Session Hash" in ln
                ),
                None,
            )
            if session and session in saved.read_bytes().splitlines():
                report = json.loads(header.read_text("utf-8-sig"))
                print(
                    "Game crash detected:", report.get("Application"), report.get("Message"), header
                )
                break


def show_logs():
    for name in ("Modding", "Database", "Lua"):
        path = data_path() / "Logs" / (name + ".log")
        print(path)
        if path.exists():
            lines = path.read_text(encoding="utf8", errors="replace").splitlines()
            for line in [
                s
                for s in lines
                if re.search("error|invalid|failed|KS_|konosuba|AXEL", s, re.IGNORECASE)
            ][-15:]:
                print(line)


def game_running(mods):
    if os.name != "nt" or mods.resolve() != mods_path().resolve():
        return False
    # A managed Python process may see only its own tasklist session.
    import ctypes
    from ctypes import wintypes

    find = ctypes.windll.user32.FindWindowW
    find.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    find.restype = wintypes.HWND
    if any(find(None, GAME + suffix) for suffix in (" (DX11)", " (DX12)", "")):
        return True
    listing = subprocess.check_output(
        [
            str(Path(os.environ["SystemRoot"]) / "System32/tasklist.exe"),
            "/FO",
            "CSV",
            "/NH",
            "/FI",
            "IMAGENAME eq CivilizationVI*",
        ],
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    return any(
        name in listing.lower() for name in (b'"civilizationvi.exe"', b'"civilizationvi_dx12.exe"')
    )


def rename_for_deploy(source, destination):
    import time

    # Indexers and antivirus can hold newly copied files briefly on Windows.
    for attempt in range(5):
        try:
            source.rename(destination)
            return
        except PermissionError:
            if os.name != "nt" or attempt == 4 or destination.exists():
                raise
            time.sleep(0.1 * (attempt + 1))


def deploy(src, files, mods, backup_dir=None):
    dest = mods / "konosuba"
    info = "konosuba.modinfo"
    if dest.resolve() == src.resolve():
        raise ValueError("Choose a separate Mods folder")
    mods.mkdir(parents=True, exist_ok=True)
    if dest.is_symlink() or dest.is_junction():
        raise ValueError("Refusing to deploy to a symlink or junction")
    uid = ET.parse(src / info).getroot().get("id")
    previous = dest
    for candidate in mods.glob("*/*.modinfo"):
        folder = candidate.parent
        if folder == dest or folder.is_symlink() or folder.is_junction() or candidate.is_symlink():
            continue
        try:
            same = ET.parse(candidate).getroot().get("id") == uid
        except (ET.ParseError, OSError):
            continue
        if same:
            if previous.exists() or len(list(folder.glob("*.modinfo"))) != 1:
                raise ValueError(f"Duplicate mod UUID {uid}: {folder}")
            previous = folder
    if dest.exists():
        if ET.parse(dest / info).getroot().get("id") != ET.parse(src / info).getroot().get("id"):
            raise ValueError("Destination belongs to a different mod")
        if all(
            (dest / f).is_file() and (dest / f).read_bytes() == (src / f).read_bytes()
            for f in files
        ) and sum(p.is_file() for p in dest.rglob("*")) == len(files):
            print("Deployment already up to date:", dest)
            return
    if game_running(mods):
        raise RuntimeError("Civilization VI is running. Exit the game before deploying.")
    tmp = mods / (".konosuba-stage-" + uuid4().hex)
    tmp.mkdir()
    old = tmp / "previous"
    try:
        stage = tmp / "konosuba"
        stage.mkdir()
        for f in files:
            (stage / f).parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(src / f, stage / f)
        if previous.exists():
            name = "konosuba-backup-" + uuid4().hex
            backup = (backup_dir or mods.parent) / name / previous.name
            try:
                backup.parent.mkdir(parents=True)
            except PermissionError:
                backup = Path(".cache/deployment").resolve() / name / previous.name
                if backup.is_relative_to(mods.resolve()):
                    raise
                backup.parent.mkdir(parents=True)
            if any(p.is_symlink() or p.is_junction() for p in previous.rglob("*")):
                raise ValueError("Refusing to replace linked files")
            shutil.copytree(previous, backup)
            for p in previous.rglob("*"):
                if (
                    p.is_file()
                    and p.read_bytes() != (backup / p.relative_to(previous)).read_bytes()
                ):
                    raise OSError("Backup mismatch")
            print("Previous version backed up to:", backup)
            rename_for_deploy(previous, old)
        try:
            rename_for_deploy(stage, dest)
        except OSError:
            if old.exists():
                rename_for_deploy(old, previous)
            raise
    finally:
        if not old.exists() or dest.exists():
            shutil.rmtree(tmp)
    print("Deployed to:", dest)


def deploy_from_checkout():
    """Keep rendering inside uv while the system interpreter handles Windows Documents."""
    import tempfile
    import tomllib
    from zipfile import ZipFile

    root = Path(__file__).resolve().parents[2]
    version = tomllib.loads((root / "pyproject.toml").read_text("utf8"))["project"]["version"]
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--stock-governors", action="store_true")
    stock = parser.parse_args().stock_governors
    flags = ["--stock-governors"] if stock else []
    suffix = "-stock-governors" if stock else ""
    for action in ("verify", "build"):
        subprocess.run(["uv", "run", "--locked", "konosuba", action, *flags], cwd=root, check=True)
    target = mods_path()
    with (
        tempfile.TemporaryDirectory() as tmp,
        ZipFile(root / "dist" / f"konosuba-{version}{suffix}.zip") as archive,
    ):
        source = Path(tmp)
        names = []
        for name in archive.namelist():
            path = Path(name)
            if path.anchor or ".." in path.parts or ":" in name or path.parts[0] != "konosuba":
                raise ValueError(name)
            rel = path.relative_to("konosuba")
            (source / rel).parent.mkdir(parents=True, exist_ok=True)
            (source / rel).write_bytes(archive.read(name))
            names.append(rel.as_posix())
        if (
            ET.parse(source / "konosuba.modinfo").getroot().get("id")
            != "d73035ec-7eb6-4350-8f89-2058e7569a49"
        ):
            raise ValueError("Invalid mod")
        deploy(source, names, target, root / ".cache/deployment")
        for name in names:
            if (source / name).read_bytes() != (target / "konosuba" / name).read_bytes():
                raise RuntimeError(f"Deployment mismatch: {name}")


if __name__ == "__main__":
    if sys.version_info < (3, 12):  # noqa: UP036 - called outside the managed environment
        raise RuntimeError("Python 3.12+ required")
    deploy_from_checkout()
