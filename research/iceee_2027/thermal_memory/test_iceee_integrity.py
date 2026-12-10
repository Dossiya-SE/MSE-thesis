"""Synthetic integrity tests only; no scientific executable is launched."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from iceee_reproduce import (
    IntegrityError, authorize, main, preflight, reserve_output, verify_file,
)


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.archive = self.root / "archive"
        self.archive.mkdir()
        self.source = self.archive / "source.csv"
        self.source.write_bytes(b"synthetic\n")
        self.digest = hashlib.sha256(b"synthetic\n").hexdigest()

    def test_matching_input(self):
        verify_file(self.source, self.digest)

    def test_tampered_input(self):
        self.source.write_bytes(b"modified")
        with self.assertRaises(IntegrityError):
            verify_file(self.source, self.digest)

    def test_missing_input(self):
        with self.assertRaises(IntegrityError):
            verify_file(self.archive / "missing", self.digest)

    def test_fresh_output_and_reuse_rejected(self):
        out = reserve_output(self.root / "new", (self.archive,))
        marker = out / "evidence.txt"
        marker.write_bytes(b"preserve")
        with self.assertRaises(IntegrityError):
            reserve_output(out, (self.archive,))
        self.assertEqual(marker.read_bytes(), b"preserve")

    def test_protected_output_rejected(self):
        with self.assertRaises(IntegrityError):
            reserve_output(self.archive / "new", (self.archive,))
        self.assertFalse((self.archive / "new").exists())

    def test_dangling_symlink_rejected(self):
        link = self.root / "link"
        link.symlink_to(self.root / "missing")
        with self.assertRaises(IntegrityError):
            reserve_output(link, (self.archive,))
        self.assertFalse((self.root / "missing").exists())

    def test_preflight_does_not_execute_or_write(self):
        manifest = {"schema_version": 1, "archive_sha256": {"source.csv": self.digest},
                    "data_sha256": self.digest, "historical_inputs_sha256": {}}
        with patch("iceee_reproduce.subprocess.run") as run:
            preflight(manifest, self.archive, "regression", self.source, None)
            run.assert_not_called()
        self.assertEqual(list(self.archive.iterdir()), [self.source])
        with self.assertRaises(IntegrityError):
            preflight(manifest, self.archive, "v1_v2", self.source, None)

    def test_cli_defaults_to_read_only(self):
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps({"schema_version": 1,
                                        "archive_sha256": {"source.csv": self.digest},
                                        "data_sha256": self.digest}))
        out = self.root / "new"
        argv = ["iceee_reproduce.py", "--stage", "regression", "--data",
                str(self.source), "--out", str(out)]
        with patch("iceee_reproduce.ROOT", self.archive), \
             patch("iceee_reproduce.MANIFEST", manifest), \
             patch("sys.argv", argv), \
             patch("iceee_reproduce.subprocess.run") as run:
            self.assertEqual(main(), 0)
            run.assert_not_called()
        self.assertFalse(out.exists())

    def test_historical_manifest_tampering_rejected(self):
        manifest = {"schema_version": 1, "archive_sha256": {},
                    "data_sha256": self.digest,
                    "historical_inputs_sha256": {"source.csv": self.digest}}
        preflight(manifest, self.archive, "v1_v2", self.source, self.archive)
        manifest["historical_inputs_sha256"]["source.csv"] = "0" * 64
        with self.assertRaises(IntegrityError):
            preflight(manifest, self.archive, "v1_v2", self.source, self.archive)

    def test_mocked_launch_and_no_overwrite(self):
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps({"schema_version": 1,
                                        "archive_sha256": {"source.csv": self.digest},
                                        "data_sha256": self.digest,
                                        "reference_environment": {"python": "3", "numpy": "2"}}))
        out = self.root / "new"
        argv = ["iceee_reproduce.py", "--stage", "regression", "--data",
                str(self.source), "--out", str(out), "--execute"]

        def fake_child(command, check):
            self.assertTrue(check)
            self.assertEqual(command[1:3], ["-E", "-B"])
            (out / "result.txt").write_bytes(b"synthetic result")

        with patch("iceee_reproduce.ROOT", self.archive), \
             patch("iceee_reproduce.MANIFEST", manifest), \
             patch("iceee_reproduce.platform.python_version", return_value="3"), \
             patch("iceee_reproduce.importlib.metadata.version", return_value="2"), \
             patch("sys.argv", argv), \
             patch("iceee_reproduce.subprocess.run", side_effect=fake_child) as run:
            self.assertEqual(main(), 0)
            self.assertEqual(main(), 1)
            run.assert_called_once()
        receipt = json.loads((out / "execution_receipt.json").read_text())
        self.assertEqual(receipt["output_sha256"]["result.txt"],
                         hashlib.sha256(b"synthetic result").hexdigest())

    def test_refits_require_opt_in(self):
        for stage in ("v1_v2", "v3"):
            authorize(stage, False, False)
            with self.assertRaises(IntegrityError):
                authorize(stage, True, False)
            authorize(stage, True, True)
        authorize("regression", True, False)


if __name__ == "__main__":
    unittest.main()
