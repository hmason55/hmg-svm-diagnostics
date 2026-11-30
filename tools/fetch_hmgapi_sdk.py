"""Verify and unpack the official HMG-API SDK pinned by this project."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile
from urllib.request import urlopen
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def pin():
    data = json.loads((ROOT / "hmgapi-sdk.json").read_text(encoding="utf-8"))
    if (set(data) != {"version", "sha256"}
            or not re.fullmatch(r"\d+\.\d+\.\d+", data["version"])
            or not re.fullmatch(r"[a-f0-9]{64}", data["sha256"])):
        raise ValueError("Invalid HMG-API release SDK pin")
    return data


def sdk_path():
    return ROOT / ".hmgapi-sdk" / pin()["sha256"]


def install(local_zip):
    release = pin()
    destination = sdk_path()
    destination.parent.mkdir(exist_ok=True)
    version = release["version"]
    url = f"https://github.com/Open-HMG/HMG-API/releases/download/v{version}/hmgapi-mod-sdk-{version}.zip"
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        stage = Path(tmp)
        sdk_zip = stage / "sdk.zip"
        if local_zip is None:
            with urlopen(url, timeout=45) as response, sdk_zip.open("wb") as output:
                shutil.copyfileobj(response, output)
        else:
            shutil.copyfile(local_zip, sdk_zip)
        with sdk_zip.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != release["sha256"]:
                raise ValueError("HMG-API SDK ZIP SHA-256 does not match the official pin")
        unpacked = stage / "sdk"
        with zipfile.ZipFile(sdk_zip) as archive:
            archive.extractall(unpacked)
        if (unpacked / "VERSION").read_text().strip() != version:
            raise ValueError("HMG-API SDK VERSION does not match its pin")
        destination.mkdir(exist_ok=True)
        shutil.copytree(unpacked, destination, dirs_exist_ok=True)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", type=Path, help="verify a locally downloaded official SDK ZIP")
    args = parser.parse_args()
    try:
        print(install(args.zip))
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        parser.exit(1, f"HMG-API SDK setup failed: {error}\n")
