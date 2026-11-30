"""Build and verify a native HMG-API package for an Android API 19 APK."""

import argparse
import json
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

from tools.fetch_hmgapi_sdk import ROOT, pin, sdk_path

MOD_ID = "svm-diagnostics"
PACKAGE_ID = "gen5w.svm.diagnostics"
APK_MEMBER = "SvmDiagnostics.apk"
VERSION_PATTERN = r"(?:0|[1-9]\d{0,2})(?:\.(?:0|[1-9]\d{0,2})){2}"


def artifact_version():
    version = (ROOT / "VERSION").read_text(encoding="ascii").strip()
    if not re.fullmatch(VERSION_PATTERN, version) or version == "0.0.0":
        raise ValueError("VERSION must be a nonzero major.minor.patch with 0–999 per part")
    return version


def manifest():
    return (ROOT / MOD_ID / "mod.json").read_text(encoding="utf-8")


def check_manifest(text, version):
    data = json.loads(text)
    if (
        set(data) != {"id", "name", "version", "hmgapi", "authors", "license", "repo",
                      "description", "apps", "provides", "vehicle"}
        or data["id"] != MOD_ID
        or not re.fullmatch(VERSION_PATTERN, version)
        or data["version"] != version
        or data["hmgapi"] != ">=" + pin()["version"]
        or not data["authors"]
        or data["license"] != "AGPL-3.0-only"
        or data["repo"] != "https://github.com/hmason55/hmg-svm-diagnostics"
        or data["apps"] != [{"apk": APK_MEMBER, "package": PACKAGE_ID}]
        or data["provides"] != {"launcher": [{"package": PACKAGE_ID, "class": ".MainActivity"}]}
        or data["vehicle"] != {"read": ["speed", "gear.park", "moving", "steering.angle", "odometer"]}
    ):
        raise ValueError("Unexpected mod identity, version, launcher or capabilities")

def run_sdk(tool, *arguments):
    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if not sdk:
        raise ValueError("Set ANDROID_HOME to an Android SDK with Build Tools 35.0.0")
    root = Path(sdk) / "build-tools" / "35.0.0"
    suffix = ".exe" if os.name == "nt" else ""
    command = (["java", "-jar", str(root / "lib/apksigner.jar")] if tool == "apksigner"
               else [str(root / (tool + suffix))])
    return subprocess.run(
        [*command, *map(str, arguments)],
        capture_output=True, text=True, check=True,
    ).stdout


def verify_apk(apk, version, release):
    with zipfile.ZipFile(apk) as archive:
        names = archive.namelist()
        if not {"AndroidManifest.xml", "classes.dex"} <= set(names):
            raise ValueError("Missing binary manifest or DEX")
        if any(name.startswith("lib/") or name.endswith(".so") for name in names):
            raise ValueError("The API 19 installer must be ABI-neutral (no native libraries)")
        if archive.testzip() is not None:
            raise ValueError("APK CRC check failed")
        if not any(b"Lhmgapi/client/HmgApi;\0" in archive.read(name)
                   for name in names if re.fullmatch(r"classes\d*\.dex", name)):
            raise ValueError("The APK does not contain the HMG-API client")
    metadata = run_sdk("aapt", "dump", "badging", apk)
    version_code = sum(int(part) * 1000 ** (2 - index)
                       for index, part in enumerate(version.split(".")))
    expected = [
        f"package: name='{PACKAGE_ID}' versionCode='{version_code}' versionName='{version}'",
        "sdkVersion:'19'",
        "targetSdkVersion:'19'",
        f"launchable-activity: name='{PACKAGE_ID}.MainActivity'",
    ]
    if any(line not in metadata for line in expected) or (release and "application-debuggable" in metadata):
        raise ValueError("APK identity, API level, activity or release build type mismatch")
    signature = run_sdk("apksigner", "verify", "--min-sdk-version", "19", "--verbose", apk)
    if "Verified using v1 scheme (JAR signing): true" not in signature:
        raise ValueError("KitKat requires an API 19-compatible v1 APK signature")


PACKAGE_MEMBERS = {"mod.json", APK_MEMBER, "META-HMGAPI/manifest.json", "META-HMGAPI/signature"}


def check_archive(path, version):
    with zipfile.ZipFile(path) as archive:
        if sorted(archive.namelist()) != sorted(PACKAGE_MEMBERS):
            raise ValueError("Unexpected, duplicate or missing mod member")
        if archive.testzip() is not None:
            raise ValueError("Mod package CRC check failed")
        check_manifest(archive.read("mod.json").decode("utf-8"), version)


def run_hmgapi(entry, *args, env=None):
    jar = sdk_path() / "lib/hmgapi-engine.jar"
    if not jar.is_file():
        raise ValueError("Run python tools/fetch_hmgapi_sdk.py before packaging")
    return subprocess.run(
        ["java", "-cp", str(jar), "hmgapi.engine." + entry, *map(str, args)],
        env=env, capture_output=True, text=True, check=True,
    ).stdout


def make_archive(payload, key, stage, name):
    if os.name != "nt":
        sdk_tool = sdk_path() / "bin/mkmodpkg.sh"
        env = dict(os.environ, OUT=str(stage.resolve() / "sdk-output"))
        subprocess.run(
            ["sh", str(sdk_tool), str(payload.resolve()), str(key)],
            env=env, capture_output=True, text=True, check=True,
        )
        return Path(env["OUT"]) / "packages" / name

    # The SDK shell packager requires Unix zip and touch. Use its signer on Windows.
    run_hmgapi("Signing", "sign", payload, key)
    archive_path = stage / name
    with zipfile.ZipFile(archive_path, "w") as archive:
        for member in sorted(PACKAGE_MEMBERS):
            entry = zipfile.ZipInfo(member, (2026, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            with (payload / member).open("rb") as source, archive.open(entry, "w") as dest:
                shutil.copyfileobj(source, dest)
    return archive_path


def host_test(archive, root):
    root.mkdir()
    env = dict(os.environ, HMGAPI_ROOT=str(root), HMGAPI_HOST="1")
    # Host mode has no device or Package Manager. Exercise the signed ZIP and engine state.
    mod_dir = root / "data/hmgapi/mods" / MOD_ID

    def engine(*args):
        result = run_hmgapi("Engine", *args, env=env)
        print(result.strip())
        return result

    engine("install", archive)
    if not (mod_dir / "mod.json").is_file():
        raise ValueError("Engine did not stage the installed mod")
    plan = engine("plan")
    if (f"{PACKAGE_ID} ({APK_MEMBER}) [{MOD_ID}]" not in plan
            or f"reads speed, gear.park, moving, steering.angle, odometer [{MOD_ID}]" not in plan):
        raise ValueError("Engine plan is missing the expected app or read-only telemetry")
    engine("remove", MOD_ID)
    if mod_dir.exists() or f"[{MOD_ID}]" in engine("plan"):
        raise ValueError("Engine retained the mod after removal")


def build(apk, output, key, release=False, test_host=False):
    version = artifact_version()
    descriptor = manifest()
    check_manifest(descriptor, version)
    key = key.resolve(strict=True)
    if key.is_relative_to(ROOT):
        raise ValueError("Keep the HMG-API author key outside the repository")
    verify_apk(apk, version, release)
    output.mkdir(parents=True, exist_ok=True)
    name = f"{MOD_ID}-{version}.zip"
    with tempfile.TemporaryDirectory(dir=output) as staging:
        stage = Path(staging)
        payload = stage / MOD_ID
        payload.mkdir()
        (payload / "mod.json").write_text(descriptor, encoding="utf-8")
        shutil.copyfile(apk, payload / APK_MEMBER)
        archive_path = make_archive(payload, key, stage, name)
        check_archive(archive_path, version)
        unpacked = stage / "verify"
        with zipfile.ZipFile(archive_path) as archive:
            archive.extractall(unpacked)
        print(run_hmgapi("Signing", "verify", unpacked).strip())
        if test_host:
            host_test(archive_path.resolve(), (stage / "head-unit").resolve())
        with archive_path.open("rb") as source:
            digest = hashlib.file_digest(source, "sha256").hexdigest()
        sums = stage / "SHA256SUMS"
        sums.write_text(f"{digest}  {name}\n", encoding="ascii", newline="\n")
        archive_path.replace(output / name)
        sums.replace(output / sums.name)
    return output / name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    parser.add_argument("--key", type=Path, required=True, help="external HMG-API author key")
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--release", action="store_true")
    parser.add_argument("--host-test", action="store_true")
    args = parser.parse_args()
    try:
        print(build(args.apk.resolve(), args.out, args.key, args.release, args.host_test))
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        detail = getattr(error, "stderr", None) or getattr(error, "stdout", None) or error
        parser.exit(1, f"Mod validation failed: {detail}\n")


if __name__ == "__main__":
    main()
