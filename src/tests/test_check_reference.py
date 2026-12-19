"""Kiểm tra quy trình đối chiếu mà không tải mã hay chạy mạng."""

from contextlib import redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from src import check_reference as check
from src.data import ROOT


class SourceTests(unittest.TestCase):
    def test_source_matches_recorded_version_and_data(self):
        self.assertEqual(len(check.SOURCES), 20)
        for number, folder, ext in [("01", "Real_data", "csv"), ("02", "Shape sets", "txt")]:
            saved = json.loads((ROOT / "data" / f"reference{number}.json").read_text())
            self.assertEqual(check.VERSION, saved["version"])
            self.assertEqual(check.SOURCES["classix/clustering.py"], saved["clustering_sha256"])
            for name, digest in saved["hashes"].items():
                self.assertEqual(check.SOURCES[f"exps/data/{folder}/{name}.{ext}"], digest)

    def setUp(self):
        self.target = Path(self.enterContext(TemporaryDirectory())) / "classix-master"
        self.enterContext(redirect_stdout(StringIO()))

    def test_download_pins_commit_escapes_spaces_then_works_offline(self):
        path = "exps/data/Shape sets/Jain.txt"
        data = b"sample\r\n"
        with patch.object(check, "SOURCES", {path: sha256(data).hexdigest()}), \
                patch.object(check, "urlopen", return_value=BytesIO(data)) as get:
            check.prepare(self.target)
            self.assertEqual((self.target / path).read_bytes(), data)
            check.prepare(self.target)
            get.assert_called_once()
            self.assertEqual(get.call_args.args[0], "https://raw.githubusercontent.com/nla-group/"
                             f"classix/{check.COMMIT}/exps/data/Shape%20sets/Jain.txt")

    def test_corrupt_download_does_not_install_or_execute_code(self):
        with patch.object(check, "urlopen", return_value=BytesIO(b"wrong")), \
                patch.object(check, "compare") as compare:
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                check.prepare(self.target, run_comparison=True)
            compare.assert_not_called()
            self.assertFalse(self.target.exists())

    def test_existing_copy_is_never_repaired_silently(self):
        self.target.mkdir()
        local = self.target / "LICENSE"
        local.write_bytes(b"local")
        with patch.object(check, "urlopen") as get:
            with self.assertRaisesRegex(ValueError, "LICENSE"):
                check.prepare(self.target)
            get.assert_not_called()
        self.assertEqual(local.read_bytes(), b"local")

    def test_interrupted_download_names_file_and_leaves_no_partial_copy(self):
        with patch.object(check, "urlopen", side_effect=TimeoutError("timeout")):
            with self.assertRaisesRegex(OSError, "LICENSE"):
                check.prepare(self.target)
        self.assertFalse(self.target.exists())

    def test_compare_uses_only_verified_files(self):
        self.target.mkdir()
        (self.target / "LICENSE").write_bytes(b"ok")
        (self.target / "extra.py").write_bytes(b"")
        with patch.object(check, "SOURCES", {"LICENSE": sha256(b"ok").hexdigest()}), \
                patch.object(check, "compare", side_effect=lambda root: self.assertEqual(
                    [p.name for p in root.iterdir()], ["LICENSE"])) as compare:
            check.prepare(self.target, run_comparison=True)
            compare.assert_called_once()
        self.assertTrue((self.target / "extra.py").exists())


class PartitionTests(unittest.TestCase):
    def test_wrong_reference_version_stops_before_fitting_group(self):
        from src import reference01

        with patch.object(reference01, "run_reference", return_value={"version": "different"}):
            with self.assertRaisesRegex(ValueError, "TN01.*version"):
                check.compare(None)

    def test_label_numbers_can_change_but_partitions_must_match_both_sources(self):
        labels = [0, 0, 1, 1]
        other = [0, 1, 0, 1]
        permuted = [7, 7, 4, 4]
        self.assertTrue(check.same_partition(labels, permuted, labels))
        self.assertFalse(check.same_partition(labels, other, labels))
        self.assertFalse(check.same_partition(labels, labels, other))
