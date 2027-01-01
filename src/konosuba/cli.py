"""Command-line entry point for building and installing KonoSuba."""

import argparse
import os
import tempfile
from importlib.metadata import version
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from . import database, local, workshop
from .render import render
from .validate import validate


def archive(src, files, dest):
    """Write only manifest files, with stable names, order and timestamps."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / dest.name
        with ZipFile(stage, "w") as z:
            for name in sorted(files):
                entry = ZipInfo("konosuba/" + name)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                z.writestr(entry, (src / name).read_bytes(), compress_type=ZIP_DEFLATED)
        stage.replace(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="Validate the mod without a game installation")
    workshop.configure(
        commands.add_parser("publish", help="Preview or submit a Steam Workshop update")
    )
    verify = commands.add_parser("verify", help="Also run SQL against local game cache copies")
    build = commands.add_parser("build", help="Build the installable mod ZIP under dist/")
    build.add_argument(
        "--no-media", action="store_true", help="Use stock icons and exclude local artwork"
    )
    deploy_cmd = commands.add_parser("deploy", help="Verify and deploy to local Mods")
    commands.add_parser("status", help="Inspect game mod registration and Lua load status")
    commands.add_parser("logs", help="Show recent game log messages")
    commands.add_parser("sdk", help="Open Steam SDK on Windows")
    commands.add_parser("mods", help="Open Mods on Windows")
    assets_cmd = commands.add_parser("assets", help="Generate loose game resources and Wwise input")
    commands.add_parser("audio", help="Convert MP3 files to Wwise WAVs")
    for sub in (build, verify, deploy_cmd, assets_cmd):
        sub.add_argument(
            "--stock-governors",
            action="store_true",
            help="Diagnostic profile without the five custom governor trees",
        )
    options = parser.parse_args()
    stock = getattr(options, "stock_governors", False)
    cmd = options.command
    if cmd == "publish":
        try:
            workshop.publish(options)
        except (ValueError, RuntimeError, OSError) as exc:
            parser.error(str(exc))
        return
    no_media = getattr(options, "no_media", False)
    if cmd in ("audio", "assets"):
        from .audio import convert

        convert()
        if cmd == "audio":
            return
    if cmd == "status":
        return local.status()
    if cmd == "logs":
        return local.show_logs()
    if cmd in ("mods", "sdk"):
        if os.name != "nt":
            parser.error("Requires Windows")
        os.startfile(
            local.mods_path()
            if cmd == "mods"
            else f"steam://run/{workshop.load_config()['sdk_app_id']}"
        )
        return
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp)
        files = render(src, include_media=not no_media, custom_governors=not stock)
        validate(src)
        print(f"Validated {len(files)} files")
        if cmd == "assets":
            if "Axel_Icons.xml" not in files:
                raise ValueError("Missing assets/images/leaders")
            local.deploy(
                src, files, Path("dist").resolve(), backup_dir=Path(".cache/deployment").resolve()
            )
        if cmd in ("verify", "deploy"):
            database.check(src)
        if cmd == "deploy":
            mods = local.mods_path()
            local.deploy(src, files, mods)
            for name in files:
                if (src / name).read_bytes() != (mods / "konosuba" / name).read_bytes():
                    raise RuntimeError(f"Deployment mismatch: {name}")
        if cmd == "build":
            suffix = ("-no-media" if no_media else "") + ("-stock-governors" if stock else "")
            target = Path("dist") / f"konosuba-{version('konosuba')}{suffix}.zip"
            archive(src, files, target)
            print(target)
