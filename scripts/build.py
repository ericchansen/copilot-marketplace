"""Assemble explicit M365 wrappers with canonical skills; no tenant access."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import struct
import subprocess
import zlib
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def contained_file(root, relative):
    path = PurePosixPath(relative)
    if "\\" in relative or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe package path: {relative}")
    candidate = root
    for part in path.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise ValueError(f"Linked package path: {relative}")
    if not candidate.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Linked file outside source: {relative}")
    if not candidate.is_file():
        raise ValueError(f"Missing package file: {relative}")
    return candidate


def icon(size, outline=False):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    rows = bytearray()
    for y in range(size):
        rows.append(0)
        for x in range(size):
            mark = size // 4 <= x < 3 * size // 4 and any(
                start <= y < start + max(1, size // 16)
                for start in (size // 3, size // 2, 2 * size // 3)
            )
            rows.extend((255, 255, 255, 255) if mark else ((0, 0, 0, 0) if outline else (0, 90, 158, 255)))
    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(bytes(rows))) + chunk(b"IEND", b"")


def package_files(root, wrapper):
    manifest = json.loads((wrapper / "manifest.json").read_text(encoding="utf-8"))
    files = {
        "manifest.json": (wrapper / "manifest.json").read_bytes(),
        "color.png": icon(192),
        "outline.png": icon(32, outline=True),
    }
    for skill in manifest.get("agentSkills", []):
        folder = skill["folder"]
        if folder != f"skills/{wrapper.name}":
            raise ValueError(f"Unexpected canonical skill folder: {folder}")
        source = root / "plugins" / wrapper.name
        tracked = subprocess.check_output(
            ["git", "-C", str(source), "ls-files", "-z", "--", f"{folder}/"],
            encoding="utf-8",
        ).split("\0")
        resources = {
            relative: contained_file(source, relative).read_bytes()
            for relative in sorted(filter(None, tracked))
        }
        if f"{folder}/SKILL.md" not in resources:
            raise ValueError(f"Missing tracked SKILL.md for {wrapper.name}")
        companions = [data for path, data in resources.items() if path != f"{folder}/SKILL.md"]
        if len(companions) > 20:
            raise ValueError(f"Too many companion files for {wrapper.name}: maximum 20")
        if any(len(data) > 5_000_000 for data in companions):
            raise ValueError(f"Companion file exceeds 5 MB for {wrapper.name}")
        if sum(map(len, companions)) > 10_000_000:
            raise ValueError(f"Companion total exceeds 10 MB for {wrapper.name}")
        files.update(resources)
        plugin = json.loads((source / "plugin.json").read_text(encoding="utf-8"))
        if manifest["version"] != plugin["version"]:
            raise ValueError(f"Version mismatch for {wrapper.name}")
    return manifest, files


def build(root=ROOT, output=None):
    output = output or root / "build"
    output.mkdir(parents=True, exist_ok=True)
    packages = []
    for wrapper in sorted((root / "m365").iterdir()):
        if not wrapper.is_dir():
            continue
        manifest, files = package_files(root, wrapper)
        if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", manifest["version"]):
            raise ValueError(f"Expected numeric release version for {wrapper.name}")
        name = f"{wrapper.name}-{manifest['version']}.zip"
        target = output / name
        temporary = target.with_suffix(".zip.tmp")
        try:
            with ZipFile(temporary, "w", ZIP_DEFLATED) as archive:
                for path, data in sorted(files.items()):
                    entry = ZipInfo(path, date_time=(2026, 1, 1, 0, 0, 0))
                    entry.compress_type = ZIP_DEFLATED
                    archive.writestr(entry, data)
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)
        packages.append({
            "file": name,
            "appId": manifest["id"],
            "version": manifest["version"],
            "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        })
    if not packages:
        raise ValueError("No M365 wrappers found")
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    info = {"sourceCommit": revision, "verification": "local-package-checks-only", "packages": packages}
    (output / "build-info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    return info


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
