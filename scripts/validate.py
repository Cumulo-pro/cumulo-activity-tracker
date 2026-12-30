#!/usr/bin/env python3
"""Validate the Activity Tracker data files.

  python scripts/validate.py                  every file listed in data/index.json
  python scripts/validate.py FILE --format 2  one file

Format 2 files are checked against schema/activity.schema.json. Format 1 files
only get the basic checks: valid JSON, unique ids and no sensitive data.

Closed years have a sha256 in the index. The file must match it byte for byte,
because it is already published on Celestia and cannot change.

PRIVATE_NAMES (environment variable) can hold a regular expression with internal
names that must never be published. It is kept out of this repository.
"""
import argparse, hashlib, json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
IPV4 = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d{1,3}){3})(?![\w-]|\.\d)")
OTHER = {
    "IPv4 written with dashes": re.compile(r"(?<![\w-])\w*-?\d{1,3}-\d{1,3}-\d{1,3}-\d{1,3}(?![\w-])"),
    "IPv6": re.compile(r"(?<![\w:])(?:[0-9a-f]{1,4}:){4,7}[0-9a-f]{1,4}(?![\w:])", re.I),
    "home directory": re.compile(r"/home/\w+"),
    "P2P identifier": re.compile(r"\b12D3Koo\w{20,}|\b[0-9a-f]{40}@"),
    "secret": re.compile(r"BEGIN [A-Z ]*PRIVATE KEY|\b\d{8,10}:AA[\w-]{30,}"),
}
DATE_IN_ID = re.compile(r"\d{4}-\d{2}-\d{2}$")


def leaks(entry):
    """Kinds of sensitive data found. The value itself is never printed."""
    text = json.dumps(entry, ensure_ascii=False)
    found = []
    versions = json.dumps([entry.get("client"), entry.get("upgrade"), entry.get("url")])
    for ip in IPV4.findall(text):
        octets = [int(x) for x in ip.split(".")]
        if max(octets) <= 255 and octets[0] not in (0, 127) and ip not in versions:
            found.append("IPv4")
    found += [kind for kind, rx in OTHER.items() if rx.search(text)]
    private = os.environ.get("PRIVATE_NAMES", "").strip()
    if private and re.search(private, text, re.I):
        found.append("internal name")
    return sorted(set(found))


def check(data, fmt, year=None):
    if not isinstance(data, list):
        return ["the file must be a JSON list"]
    errors = []
    if fmt == 2:
        from jsonschema import Draft202012Validator
        schema = json.loads((ROOT / "schema/activity.schema.json").read_text(encoding="utf-8"))
        for e in Draft202012Validator(schema).iter_errors(data):
            path = list(e.path)
            entry = data[path[0]] if path else {}
            name = entry.get("id", f"entry {path[0]}") if isinstance(entry, dict) and path else "file"
            field = ".".join(map(str, path[1:]))
            errors.append(f"{name}: {field + ': ' if field else ''}{e.message[:200]}")
    entries = [x for x in data if isinstance(x, dict)]
    ids = [x.get("id") for x in entries]
    errors += [f"{i}: duplicated id" for i in sorted({i for i in ids if ids.count(i) > 1}, key=str)]
    for x in entries:
        errors += [f"{x.get('id')}: possible sensitive data ({kind})" for kind in leaks(x)]
        if fmt == 2:
            date = str(x.get("date"))
            if year and not date.startswith(str(year)):
                errors.append(f"{x.get('id')}: the date is not in {year}")
            m = DATE_IN_ID.search(str(x.get("id")))
            if m and m.group(0) != date[:10]:
                errors.append(f"{x.get('id')}: the date of the id does not match the field date")
            w = x.get("window")
            if isinstance(w, dict) and w.get("end") and w["end"] < str(w.get("start")):
                errors.append(f"{x.get('id')}: window.end is before window.start")
    if fmt == 2:
        for a, b in zip(entries, entries[1:]):
            if str(a.get("date")) < str(b.get("date")):
                errors.append(f"{b.get('id')}: out of order, newest goes first")
    return errors


def run(path, fmt, year=None):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"{path.name}: cannot be read: {e}")
        return False
    errors = check(data, fmt, year)
    for e in errors:
        print(f"{path.name}: {e}")
    if not errors:
        print(f"{path.name}: OK, {len(data)} entries")
    return not errors


def closed(path, item):
    """A closed year must be identical to the file published on Celestia."""
    if "celestia" in item and not item.get("sha256"):
        print(f"{path.name}: published on Celestia, but sha256 is missing in index.json")
        return False
    if not item.get("sha256") or not path.exists():
        return True
    if hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]:
        print(f"{path.name}: OK, identical to the published record")
        return True
    print(f"{path.name}: CHANGED. This year is closed: restore the file and use a correction entry instead")
    return False


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--format", type=int, choices=(1, 2), default=2)
    a = ap.parse_args()
    if a.file:
        ok = run(pathlib.Path(a.file), a.format)
    else:
        index = json.loads((ROOT / "data/index.json").read_text(encoding="utf-8"))
        ok = index["current"] in [f["file"] for f in index["files"]]
        if not ok:
            print("index.json: the current file is not in the list")
        for f in index["files"]:
            year = f["file"][:4] if f["format"] == 2 else None
            ok = run(ROOT / "data" / f["file"], f["format"], year) and ok
            ok = closed(ROOT / "data" / f["file"], f) and ok
        ok = run(ROOT / "examples/examples.json", 2) and ok
    sys.exit(0 if ok else 1)
