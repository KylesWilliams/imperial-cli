"""Dependency-free GMod addon scaffolding and ZIP packaging."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

NAME = re.compile(r"[a-z][a-z0-9_-]{1,63}\Z")
EXCLUDED = {".git", ".github", "__pycache__", ".venv", "node_modules"}

def scaffold(root, name, template='shared'):
    if template not in {'shared', 'client', 'server'}:
        raise ValueError('unknown addon template')
    if not NAME.fullmatch(name):
        raise ValueError("use 2-64 lowercase letters, digits, hyphens or underscores")
    root = Path(root)
    target = root / name
    target.mkdir(parents=True, exist_ok=False)
    (target / "lua" / "autorun").mkdir(parents=True)
    folder = target / "lua" / "autorun"
    if template != "shared":
        folder = folder / template
        folder.mkdir()
    (folder / (name.replace("-", "_") + ".lua")).write_text(
        f"-- Add {template} initialization here.\n", encoding="utf-8")
    (target / "README.md").write_text("# " + name + "\n\nGarry's Mod addon.\n", encoding="utf-8")
    return target

def validate(root):
    root = Path(root)
    if not root.is_dir():
        return ["addon directory does not exist"]
    if not (root / "lua").is_dir() and not any((root / d).is_dir() for d in ("models", "materials", "sound", "maps")):
        return ["no recognized addon content directory"]
    return []

def package_entries(root):
    root = Path(root).resolve()
    problems = validate(root)
    if problems:
        raise ValueError("; ".join(problems))
    # Whitelist engine content directories; do not include config or arbitrary root files.
    allowed = ("lua", "models", "materials", "sound", "maps", "particles", "resource")
    entries = []
    for folder in allowed:
        base = root / folder
        if base.is_symlink() or not base.is_dir():
            continue
        for file in sorted(base.rglob("*")):
            relative = file.relative_to(root)
            if any(p.startswith(".") or p in EXCLUDED for p in relative.parts):
                continue
            if any((root / Path(*relative.parts[:i])).is_symlink() for i in range(1, len(relative.parts)+1)):
                continue
            if file.is_file():
                entries.append((file, relative.as_posix()))
    if not entries:
        raise ValueError("no packageable files")
    return entries


def package(root, output):
    root, output = Path(root).resolve(), Path(output).resolve()
    if output.is_relative_to(root):
        raise ValueError("output ZIP must be outside addon directory")
    if output.exists():
        raise FileExistsError(output)
    entries = package_entries(root)
    with ZipFile(output, "x", ZIP_DEFLATED) as archive:
        for file, name in entries:
            archive.write(file, name)
    return len(entries)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="command", required=True)
    new = subs.add_parser("new"); new.add_argument("name"); new.add_argument("--root", default=".")
    new.add_argument("--template", choices=["shared", "client", "server"], default="shared")
    listing = subs.add_parser("list", help="Preview exactly which files would be included in a ZIP"); listing.add_argument("root")
    check = subs.add_parser("validate"); check.add_argument("root")
    pack = subs.add_parser("package"); pack.add_argument("root"); pack.add_argument("output")
    args = p.parse_args(argv)
    try:
        if args.command == "new":
            print(scaffold(args.root, args.name, args.template))
        elif args.command == "list":
            print(json.dumps([{"path": name, "bytes": path.stat().st_size} for path, name in package_entries(args.root)], indent=2))
        elif args.command == "validate":
            issues = validate(args.root)
            print("\n".join(issues) if issues else "Basic structure OK")
            return int(bool(issues))
        else:
            print(f"Packaged {package(args.root,args.output)} files")
    except (OSError, ValueError) as e:
        p.exit(1, f"error: {e}\n")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
