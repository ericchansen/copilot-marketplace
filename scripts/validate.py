"""Check catalog references and native manifest schemas, not service acceptance."""

import json
from urllib.request import urlopen
from zipfile import ZipFile

import jsonschema

from build import ROOT, contained_file


def main():
    schemas = {}

    def validate(document, url):
        if url not in schemas:
            with urlopen(url, timeout=30) as response:
                schemas[url] = json.load(response)
        # Upstream schemas contain ECMA regexes in unused definitions; do not
        # compile those as Python regexes during schema meta-validation.
        jsonschema.validators.validator_for(schemas[url])(schemas[url]).validate(document)

    catalog = json.loads((ROOT / ".github/plugin/marketplace.json").read_text())
    for entry in catalog["plugins"]:
        manifest = json.loads(contained_file(ROOT, entry["source"] + "/plugin.json").read_text())
        if (entry["name"], entry["version"]) != (manifest["name"], manifest["version"]):
            raise ValueError(f"Catalog mismatch: {entry['name']}")
        if "$schema" in manifest:
            validate(manifest, "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json")
    info = json.loads((ROOT / "build/build-info.json").read_text())
    for package in info["packages"]:
        with ZipFile(contained_file(ROOT / "build", package["file"])) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            if manifest["manifestVersion"] != "1.31":
                raise ValueError("Expected app manifest 1.31")
            validate(manifest, "https://developer.microsoft.com/json-schemas/teams/v1.31/MicrosoftTeams.schema.json")
    print("Catalog and native manifest schema checks passed. M365 runtime not verified.")


if __name__ == "__main__":
    main()
