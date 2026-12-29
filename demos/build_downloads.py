"""Build clean ZIP downloads from the tier demo manifests."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ARTIFACTS = ROOT / "artifacts"
DOWNLOADS = ROOT / "downloads"


def build() -> list[Path]:
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    archives = []
    for directory in sorted(ARTIFACTS.iterdir()):
        if not directory.is_dir():
            continue
        manifest_path = directory / "delivery_manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        names = manifest["files"] + ["delivery_manifest.json"]
        destination = DOWNLOADS / f"{directory.name}.zip"
        with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
            for name in names:
                path = (directory / name).resolve()
                if directory.resolve() not in path.parents or not path.is_file():
                    raise ValueError(f"missing or unsafe demo file: {name}")
                archive.write(path, name)
        archives.append(destination)
    return archives


if __name__ == "__main__":
    for item in build():
        print(item.name)
