#!/usr/bin/env python3
"""Checks a folder of voice guide recordings and packs it.

    python scripts/pack_voice.py <code> <folder>             check and pack
    python scripts/pack_voice.py <code> <folder> --publish   and publish it

<code> is the language ("uk"). <folder> has sections/, cues/ and counts/ with
the WAV files listed in RECORDINGS.md. Publishing needs the GitHub CLI and
write access: it uploads the zip to a release and adds it to voices.json;
commit that file afterwards.
"""
import hashlib
import json
import re
import subprocess
import sys
import wave
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "otonielpv/libretracks-languages"
MAX_SECONDS = 6


def expected():
    listed = (ROOT / "RECORDINGS.md").read_text(encoding="utf-8")
    return re.findall(r"`((?:sections|cues|counts)/\w+\.wav)`", listed)


def problems(folder):
    found = []
    wanted = expected()
    for name in wanted:
        path = folder / name
        if not path.exists():
            found.append(f"missing: {name}")
            continue
        try:
            with wave.open(str(path)) as clip:
                seconds = clip.getnframes() / clip.getframerate()
        except (wave.Error, EOFError) as error:
            found.append(f"{name}: not a PCM WAV ({error})")
            continue
        if not 0.1 <= seconds <= MAX_SECONDS:
            found.append(f"{name}: lasts {seconds:.1f} s")
    for path in folder.rglob("*.wav"):
        name = path.relative_to(folder).as_posix()
        if name not in wanted:
            found.append(f"not used by the app: {name}")
    return found


def main():
    args = [arg for arg in sys.argv[1:] if arg != "--publish"]
    if len(args) != 2 or not re.fullmatch(r"[a-z]{2,3}(-[A-Za-z0-9]{2,8})*", args[0]):
        sys.exit(__doc__)
    code, folder = args[0], Path(args[1])
    if found := problems(folder):
        sys.exit("\n".join(found))

    target = ROOT / "dist" / f"voice-{code}.zip"
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as pack:
        for name in expected():
            # A fixed date: the same recordings give the same file.
            entry = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            pack.writestr(entry, (folder / name).read_bytes())
    data = target.read_bytes()
    sha256 = hashlib.sha256(data).hexdigest()
    revision = sha256[:12]
    print(f"{target}: {len(data) / 1e6:.1f} MB, revision {revision}")
    if "--publish" not in sys.argv:
        return

    tag = f"voice-{code}-{revision}"
    subprocess.run(
        ["gh", "release", "create", tag, str(target), "--repo", REPO,
         "--title", f"Voice guide: {code}", "--notes", f"Voice guide recordings ({code})."],
        check=True,
    )
    voices_path = ROOT / "voices.json"
    voices = json.loads(voices_path.read_text(encoding="utf-8"))
    voices[code] = {
        "url": f"https://github.com/{REPO}/releases/download/{tag}/{target.name}",
        "sha256": sha256,
        "revision": revision,
        "sizeBytes": len(data),
    }
    voices_path.write_text(
        json.dumps(voices, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    print("voices.json updated: commit it, and the next build adds it to the manifest.")


if __name__ == "__main__":
    main()
