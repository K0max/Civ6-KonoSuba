"""Convert local audio only. The XML is a planning document, not a Wwise bank."""

import csv
import json
import re
import subprocess
import tempfile
import wave
from pathlib import Path
from xml.etree import ElementTree as E


def event_name(key):
    if key.startswith("leader_"):
        return "Play_Music_" + key[7:].title() + "_Theme"
    if key.startswith("civ_"):
        name = key.split("_")[1]
        return "Play_Music_Axel_" + {"main": "Peace", "peace": "Night"}.get(name, name.title())
    return "Play_Music_Axel_" + re.sub("[^a-zA-Z0-9_]+", "_", key.removeprefix("event_")).title()


def convert(root=None):
    root = Path.cwd() if root is None else Path(root)
    base = root / "assets/music"
    index = base / "manifest.json"
    meta = (
        {(base / r["file"]).resolve(): r for r in json.loads(index.read_text(encoding="utf-8-sig"))}
        if index.exists()
        else {}
    )
    rows = []
    out = root / "raw_audio_wav"
    out.mkdir(exist_ok=True)
    xml = E.Element(
        "Audio_Config", Status="Draft", Bank="Axel_Music", SampleRate="48000", Format="PCM16"
    )
    seen = set()
    for folder in (root / "assets", root / "raw_assets"):
        for p in sorted(folder.rglob("*")):
            if p.suffix.lower() != ".mp3":
                continue
            data = meta.get(p.resolve(), {})
            key = data.get("id", p.stem)
            ev = event_name(key)
            if ev.lower() in seen:
                raise ValueError(f"Duplicate event {ev}")
            seen.add(ev.lower())
            rel = p.relative_to(base if p.is_relative_to(base) else root).with_suffix(".wav")
            dst = out / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=out) as temp:
                tmp = Path(temp) / "track.wav"
                subprocess.run(
                    [
                        "ffmpeg",
                        "-nostdin",
                        "-v",
                        "error",
                        "-xerror",
                        "-i",
                        str(p),
                        "-map",
                        "0:a:0",
                        "-map_metadata",
                        "-1",
                        "-ar",
                        "48000",
                        "-ac",
                        "2",
                        "-c:a",
                        "pcm_s16le",
                        str(tmp),
                    ],
                    check=True,
                )
                with wave.open(str(tmp)) as w:
                    if w.getparams()[:3] != (2, 2, 48000) or not w.getnframes():
                        raise ValueError(p)
                    duration = w.getnframes() / 48000
                tmp.replace(dst)
            row = {
                "Event": ev,
                "File": rel.as_posix(),
                "Source": p.relative_to(root).as_posix(),
                "Title": data.get("title_ja", p.stem),
                "Usage": data.get("usage", ""),
                "Seconds": f"{duration:.3f}",
            }
            rows.append(row)
            E.SubElement(xml, "Event", Name=ev, Source=rel.as_posix(), Action="Play", Id=key)
    if not rows:
        raise ValueError("No MP3s in assets/ or raw_assets/")
    with (out / "events.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    E.indent(xml)
    E.ElementTree(xml).write(out / "Audio.xml", encoding="utf8", xml_declaration=True)
    print(f"{len(rows)} verified stereo 48 kHz PCM16 WAVs in {out}")
