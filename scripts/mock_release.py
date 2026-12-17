"""Inspect release bytes and illustrate promotion without deployment APIs."""

import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from build import ROOT, contained_file


def simulate(directory):
    info = json.loads((directory / "build-info.json").read_text(encoding="utf-8"))
    if not info["packages"]:
        raise ValueError("No packages to simulate")
    for package in info["packages"]:
        file = contained_file(directory, package["file"])
        if hashlib.sha256(file.read_bytes()).hexdigest() != package["sha256"]:
            raise ValueError(f"Artifact hash mismatch: {package['file']}")
        with ZipFile(file) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            if (manifest["id"], manifest["version"]) != (package["appId"], package["version"]):
                raise ValueError(f"Artifact identity mismatch: {package['file']}")
    return {"mode": "simulation-only", "sourceCommit": info["sourceCommit"],
            "personalInstallation": "simulated-not-deployed",
            "runtimeVerification": "not-performed",
            "organizationCatalog": "illustrative-only-not-submitted",
            "promotionAuthorized": False}


if __name__ == "__main__":
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build"
    print(json.dumps(simulate(directory), indent=2))
