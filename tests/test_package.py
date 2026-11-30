import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from tools.build_package import PACKAGE_MEMBERS, artifact_version, check_archive, check_manifest, manifest
from tools.fetch_hmgapi_sdk import install


class PackageTest(unittest.TestCase):
    def test_manifest_and_version(self):
        check_manifest(manifest(), artifact_version())
        for invalid in ("0.1.0", "0.2.0-build.1", "0.02.0"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                check_manifest(manifest(), invalid)

    def test_additional_capabilities_are_rejected(self):
        for declaration in ({"hooks": {}}, {"network": {}}, {"services": []},
                            {"vehicle": {"commands": ["guide_lines"]}},
                            {"vehicle": {"read": ["speed", "gear.park", "moving", "steering.angle", "odometer"]}}):
            with self.subTest(declaration=declaration), self.assertRaises(ValueError):
                check_manifest(json.dumps({**json.loads(manifest()), **declaration}), artifact_version())

    def test_archive_contains_only_apk_mod_and_signature_members(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "package.zip"
            with ZipFile(path, "w") as archive:
                for member in sorted(PACKAGE_MEMBERS):
                    archive.writestr(member, manifest() if member == "mod.json" else "layout fixture")
            check_archive(path, artifact_version())
            with ZipFile(path, "a") as archive:
                archive.writestr("../escaped", "")
            with self.assertRaises(ValueError):
                check_archive(path, artifact_version())

    def test_modified_sdk_never_unpacks(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sdk.zip"
            path.write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                install(path)
