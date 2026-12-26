#!/usr/bin/env python3
"""Install the pinned Fabric Waystones release and its libraries from Modrinth."""

import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile
from urllib.request import Request, urlopen


CDN = "https://cdn.modrinth.com/data/"
ARTIFACTS = (
    (
        "MBAkmtvl/versions/sJqLDx6z/balm-fabric-26.1.2-26.1.2.16.jar",
        "6467883bc55c90fad838ab6689d991f5ca717cbd462129260cad1329cfe690521dd"
        "a4c077850c5c63a18d1ee70a685004adc863476e99ac6e7e9ad878b731682",
    ),
    (
        "bi4iCmsw/versions/u9XumgCL/shogi-fabric-26.1.2-26.1.2.12.jar",
        "41d890700b37fdd0987ca21d9ee38f11947ce20b8751d09440868362da0c4b53fa"
        "0ed6bb76494afcdda43f5fbe02f36e28449fb6b5c7350804c83809c6cde8cf",
    ),
    (
        "LOpKHB2A/versions/oCv3D6bm/waystones-fabric-26.1.2-26.1.2.19.jar",
        "e7eb3f5d4a76cf4e11196e30eb5986965bbeeb945cda748ce7028bb9700cb6d21da"
        "74215ea7444af2d3dbb6a7fd74dd56a4578733c203b17d829fbb83b4754a4",
    ),
)


def install(mods_dir):
    mods_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".waystones-", dir=mods_dir) as directory:
        pending = []
        for artifact, expected_hash in ARTIFACTS:
            name = artifact.rsplit("/", 1)[1]
            destination = mods_dir / name
            prefix = name.split("-fabric-", 1)[0]
            for existing in mods_dir.glob(f"{prefix}-*.jar"):
                if existing != destination:
                    raise ValueError(f"Move {existing} out of the mods directory before installing")

            path = destination
            if not destination.exists():
                path = Path(directory) / f"{name}.download"
                request = Request(CDN + artifact, headers={"User-Agent": "awesome-minecraft/1.0"})
                with urlopen(request, timeout=30) as response, path.open("wb") as output:
                    shutil.copyfileobj(response, output)
                pending.append((path, destination))

            if hashlib.sha512(path.read_bytes()).hexdigest() != expected_hash:
                raise ValueError(f"SHA-512 mismatch for {path}")
            if path == destination:
                print(f"Already installed {name}")

        for path, destination in pending:
            path.replace(destination)
            print(f"Installed {destination.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mods_dir", type=Path, help="Path to the client or server mods directory")
    args = parser.parse_args()
    try:
        install(args.mods_dir)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Waystones installation failed: {exc}\n")


if __name__ == "__main__":
    main()
