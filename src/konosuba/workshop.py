"""Prepare Steam Workshop updates. Only explicit --submit calls may change Steam."""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

if __package__:
    from .local import GAME
else:
    from local import GAME

LANGUAGES = ("english", "schinese", "tchinese", "japanese", "koreana")


def configure(parser):
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--item-id", help="Existing Steam Workshop PublishedFileId")
    target.add_argument("--create", action="store_true", help="Create a new private Workshop item")
    parser.add_argument("--preview", type=Path, help="Cover image (JPEG/PNG, under 1 MiB)")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument(
        "--titles-only", action="store_true", help="Keep descriptions, files and cover"
    )
    scope.add_argument(
        "--metadata-only", action="store_true", help="Replace titles, descriptions and tags only"
    )
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        "--check-steam",
        action="store_true",
        help="Check the SDK and Steam login without submitting",
    )
    action.add_argument(
        "--submit", action="store_true", help="Send updates to Steam (default is offline preview)"
    )


def metadata(docs, titles_only):
    titles = json.loads((docs / "workshop-titles.json").read_text("utf-8-sig"))
    if not isinstance(titles, dict) or set(titles) != set(LANGUAGES):
        raise ValueError(f"Expected Workshop title keys: {', '.join(LANGUAGES)}")
    body = None
    if not titles_only:
        body = (docs / "workshop.md").read_text("utf-8-sig").strip()
        if not body or "\0" in body or len(body.encode()) >= 8000:
            raise ValueError("Workshop description must be 1–7999 UTF-8 bytes without NUL")
    updates = []
    for language in LANGUAGES:
        title = titles[language]
        if (
            not isinstance(title, str)
            or not title.strip()
            or not title.isprintable()
            or len(title.encode()) > 128
        ):
            raise ValueError(f"Invalid {language} title (limit 128 UTF-8 bytes)")
        updates.append({"language": language, "title": title, "description": body})
    return updates


def cover_path(path):
    from PIL import Image

    path = path.resolve(strict=True)
    if path.stat().st_size >= 1024 * 1024:
        raise ValueError("Workshop preview must be under 1 MiB")
    with Image.open(path) as image:
        if image.format not in ("JPEG", "PNG") or path.suffix.lower() not in (
            ".jpg",
            ".jpeg",
            ".png",
        ):
            raise ValueError("Use a PNG or JPEG Workshop preview")
        image.verify()
    return str(path)


def steam(plan, tmp):
    if os.name != "nt":
        raise RuntimeError("Steam submission requires Windows and the Civilization VI SDK")
    common = Path(os.environ["ProgramFiles(x86)"]) / "Steam/steamapps/common"
    game = Path(os.environ.get("CIV6_GAME", common / GAME))
    sdk = Path(os.environ.get("CIV6_SDK", game.with_name(GAME + " SDK"))) / "ModUploader"
    for name in ("steam_appid.txt", "Steamworks.NET.dll", "CSteamworks.dll", "steam_api64.dll"):
        if not (sdk / name).is_file():
            raise RuntimeError(
                f"Missing {name} in {sdk}. Set CIV6_SDK to the Civilization VI SDK root."
            )
    if (sdk / "steam_appid.txt").read_text("utf-8-sig").strip() != "404350":
        raise RuntimeError("Unexpected Steam SDK AppID (expected 404350)")
    request = tmp / "request.json"
    request.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf8")
    shell = Path(os.environ["ProgramFiles"]) / "PowerShell/7/pwsh.exe"
    if not shell.is_file():
        shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    script = Path(__file__).with_name("workshop.ps1").resolve()
    process = subprocess.Popen(
        [shell, "-NoProfile", "-NonInteractive", "-File", script, request],
        cwd=sdk.resolve(),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf8",
        errors="replace",
    )
    # The native SDK can print account details. Forward only our own status messages.
    last = None
    with process:
        for line in process.stdout:
            if line.startswith("KSUG "):
                last = line[5:].strip()
                print(last, flush=True)
    if process.returncode or last != "OK":
        raise RuntimeError(
            "Steam operation stopped. Check the last reported language and item ID. "
            "If the SDK cannot initialize under uv, run python src/konosuba/workshop.py "
            "with the same options from a signed-in Windows session."
        )


def prepare(source, preview):
    from .render import render
    from .validate import validate

    if preview:
        cover_path(preview)
    source.mkdir()
    files = render(source)
    validate(source)
    if "Axel_Icons.xml" not in files:
        raise ValueError("Missing full mod artwork. Run from the repository root.")
    print(f"Validated {len(files)} mod files.")


def publish(options):
    if os.name == "nt" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    item = options.item_id or (None if options.create else os.environ.get("CIV6_WORKSHOP_ID"))
    if item is not None and (
        not item.isascii() or not item.isdecimal() or not 0 < int(item) < 2**64 - 1
    ):
        raise ValueError("Expected a numeric Steam Workshop item ID")
    if options.submit and not (options.create or item):
        raise ValueError("Specify --item-id ID or --create for submission")
    page_only = options.titles_only or options.metadata_only
    if page_only and (options.create or options.preview):
        raise ValueError("Page-only updates cannot create an item or replace its cover")
    if options.create and not options.preview:
        raise ValueError("Provide --preview PATH for a new private item")
    updates = metadata(Path("docs"), options.titles_only)
    preview = str(options.preview.resolve(strict=True)) if options.preview else None
    print(
        "SUBMIT" if options.submit else "PREVIEW",
        item or ("new private item" if options.create else "(no target)"),
    )
    for update in updates:
        title = update["title"]
        if sys.stdout.isatty() and not options.submit:
            print(update["language"], title)
        else:
            print(f"{update['language']} title: {len(title.encode())} UTF-8 bytes")
    staging = Path(".cache/workshop").resolve()
    staging.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=staging) as tmp:
        root = Path(tmp)
        content = None
        if not page_only:
            source = root / "konosuba"
            if __package__:
                prepare(source, options.preview)
            else:
                # Keep the Steam client in the Windows user's interpreter, just like local.py.
                subprocess.run(
                    [
                        "uv",
                        "run",
                        "--locked",
                        "python",
                        "-m",
                        "konosuba.workshop",
                        source,
                        *([preview] if preview else []),
                    ],
                    check=True,
                )
            content = str(source)
            print(f"Chinese description for all languages. Cover: {preview or 'unchanged'}")
        elif options.metadata_only:
            print("Updating titles, descriptions and tags. Files and cover are preserved.")
        else:
            print("Titles only. Existing descriptions, files and cover are preserved.")
        tags = ["Civilizations", "Leaders"] if options.create or options.metadata_only else None
        if tags:
            print("Workshop tags:", ", ".join(tags))
        if not options.submit and not options.check_steam:
            print("Offline preview only. No Steam requests sent.")
            return
        steam(
            {
                "submit": options.submit,
                "create": options.create,
                "item": item,
                "updates": updates,
                "tags": tags,
                "content": content,
                "preview": preview,
            },
            root,
        )


if __name__ == "__main__":
    if __package__:
        # Private build worker. Never calls Steam.
        prepare(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        configure(parser)
        try:
            publish(parser.parse_args())
        except (RuntimeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
            parser.error(str(exc))
