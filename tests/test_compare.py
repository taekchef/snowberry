"""Verify old/new labels for the offline turntable and zipped motion previews."""
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, 'path', sys.path.copy()):
    compare = runpy.run_path(str(ROOT/'site/compare.py'))


class ComparisonTests(unittest.TestCase):
    def test_motion_archive_and_unpacked_folder_agree(self):
        # Reading the version must not execute any script in the old package.
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)/'Snowberry-Motion'
            archive = Path(tmp)/'preview.zip'
            meta = Path('companion/macos/live_build.py')
            (folder/meta).parent.mkdir(parents=True)
            source = "raise RuntimeError()\ninfo.update(CFBundleShortVersionString='3.5.0')\n"
            (folder/meta).write_text(source, encoding='utf-8')
            with ZipFile(archive, 'w') as out:
                out.writestr('Snowberry-Motion/'+meta.as_posix(), source)
            for path in (folder, Path(tmp), archive):
                with self.subTest(path=path), compare['baseline'](path) as root:
                    version = compare['baseline_version']
                    self.assertEqual(version(root, True, None), '3.5')
                    self.assertEqual(version(root, True, '3.5'), '3.5')
                    with self.assertRaises(ValueError):
                        version(root, True, '3.4')

    def test_legacy_directory_and_labels(self):
        version = compare['baseline_version']
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertEqual(version(folder, False, None), '3.2')
            self.assertEqual(version(folder, True, None), '3.3')
            self.assertEqual(version(folder, True, '3.4'), '3.4')
            for label in ('', '3', '3.4.0', '3.5<script>'):
                with self.assertRaises(ValueError):
                    version(folder, True, label)

    def test_preview_and_live_package_have_the_same_version(self):
        self.assertEqual(compare['baseline_version'](ROOT, True, None), compare['CURRENT'])


if __name__ == '__main__':
    unittest.main()
