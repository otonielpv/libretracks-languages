#!/usr/bin/env python3
"""Builds the text pack of every translated language and manifest.json.

    python scripts/build_texts.py <LibreTracks checkout>

The translations live in the LibreTracks repository, where Weblate sends them.
A language is published when 80 % of it is translated, and what is missing shows
in English in the app. If it drops below that, its last revision stays.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/otonielpv/libretracks-languages/main"
SURFACES = {
    "app": "apps/desktop/src/locales",
    "remote": "apps/remote/src/locales",
    "eq": "packages/shared/src/eq/locales",
}
# These come inside the app.
BUNDLED = {"en", "es", "pt-BR"}
MINIMUM_PERCENT = 80
CODE = re.compile(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*")
PLURAL = re.compile(r"_(zero|one|two|few|many|other)$")
PLACEHOLDER = re.compile(r"\{\{\s*([^},\s]+)")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def flat(tree, prefix=""):
    """{"a": {"b": "x"}} as {"a.b": "x"}, without the empty texts."""
    out = {}
    for key, value in tree.items():
        if isinstance(value, dict):
            out.update(flat(value, f"{prefix}{key}."))
        elif isinstance(value, str) and value.strip():
            out[prefix + key] = value
    return out


def nested(texts):
    tree = {}
    for key, value in texts.items():
        *parents, last = key.split(".")
        node = tree
        for parent in parents:
            node = node.setdefault(parent, {})
        node[last] = value
    return tree


def unit(key):
    """The forms of a plural are one text: languages have different forms."""
    return PLURAL.sub("", key)


def units(texts):
    """Each text with the placeholders it may use."""
    out = {}
    for key, value in texts.items():
        out.setdefault(unit(key), set()).update(PLACEHOLDER.findall(value))
    return out


def usable(source, texts):
    """Drops what the app does not know: other keys, other placeholders."""
    known = units(source)
    return {
        key: value
        for key, value in texts.items()
        if unit(key) in known and set(PLACEHOLDER.findall(value)) <= known[unit(key)]
    }


def build_pack(checkout, code):
    """The pack of a language and the percentage of it that is translated."""
    pack, total, done = {"code": code}, 0, 0
    for surface, folder in SURFACES.items():
        source = flat(read(checkout / folder / "en.json"))
        path = checkout / folder / f"{code}.json"
        texts = usable(source, flat(read(path))) if path.exists() else {}
        total += len(units(source))
        done += len(units(texts))
        pack[surface] = nested(texts)
    guide = ROOT / "guide" / f"{code}.json"
    if guide.exists():
        pack["guide"] = read(guide)
    return pack, done * 100 // total


def write_pack(pack):
    body = json.dumps(pack, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    revision = hashlib.sha256(body.encode()).hexdigest()[:12]
    data = json.dumps(
        {"revision": revision, **pack}, ensure_ascii=False, separators=(",", ":")
    ).encode()
    path = ROOT / "texts" / pack["code"] / f"{revision}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        data = path.read_bytes()
    else:
        path.write_bytes(data)
    return {
        "url": f"{RAW}/{path.relative_to(ROOT).as_posix()}",
        "sha256": hashlib.sha256(data).hexdigest(),
        "revision": revision,
        "sizeBytes": len(data),
    }


def main(checkout):
    manifest_path = ROOT / "manifest.json"
    before = read(manifest_path) if manifest_path.exists() else {"languages": []}
    languages = {
        entry["code"]: {key: entry[key] for key in ("code", "progress", "texts")}
        for entry in before["languages"]
        if "texts" in entry
    }
    keep = {entry["texts"]["url"] for entry in languages.values()}
    codes = {path.stem for folder in SURFACES.values() for path in (checkout / folder).glob("*.json")}
    if "en" not in codes:
        sys.exit(f"{checkout} has no English texts: is it a LibreTracks checkout?")
    for code in sorted(codes - BUNDLED):
        if not CODE.fullmatch(code):
            print(f"{code}: not a language code, skipped")
            continue
        pack, percent = build_pack(checkout, code)
        if percent < MINIMUM_PERCENT:
            kept = ", the published revision stays" if code in languages else ""
            print(f"{code}: {percent} % translated, needs {MINIMUM_PERCENT} %{kept}")
            continue
        languages[code] = {"code": code, "progress": percent, "texts": write_pack(pack)}
        print(f"{code}: {percent} % translated, revision {languages[code]['texts']['revision']}")

    voices_path = ROOT / "voices.json"
    for code, voice in (read(voices_path) if voices_path.exists() else {}).items():
        languages.setdefault(code, {"code": code, "progress": 0})["voice"] = voice

    manifest = {"languages": [languages[code] for code in sorted(languages)]}
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    # The previous revision stays: a manifest may be cached for some minutes.
    keep |= {entry["texts"]["url"] for entry in languages.values() if "texts" in entry}
    for path in (ROOT / "texts").glob("*/*.json"):
        if f"{RAW}/{path.relative_to(ROOT).as_posix()}" not in keep:
            path.unlink()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]))
