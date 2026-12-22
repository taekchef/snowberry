"""Release staging must preserve input bytes and produce ordinary, portable ZIPs."""
import errno
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from release import MODELS, archive, bundle_models, stage_immutable


class StagingTests(unittest.TestCase):
    def test_archive_on_same_volume_and_copy_fallback(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'action.png'
            original = bytes(range(256))*5000
            source.write_bytes(original)
            direct, fallback = root/'normal', root/'fallback'
            direct.mkdir()
            fallback.mkdir()
            stage_immutable(source, direct/source.name)
            with patch('release.os.link', side_effect=OSError(errno.EXDEV, 'different volumes')):
                stage_immutable(source, fallback/source.name)
                self.assertFalse(source.samefile(fallback/source.name))
            a, b = root/'a.zip', root/'b.zip'
            archive(direct, a, 'Kit/')
            archive(fallback, b, 'Kit/')
            self.assertEqual(a.read_bytes(), b.read_bytes())
            (direct/source.name).unlink()
            self.assertEqual(source.read_bytes(), original)
            with ZipFile(a) as z:
                self.assertEqual(z.read('Kit/action.png'), original)

    def test_source_models_has_explicit_inputs(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            src=root/'Snowberry-Source.zip'
            with ZipFile(src,'w') as z:
                z.comment=b'commit'
                z.writestr('Snowberry-Source/README.md','Hello')
            for key,stem in MODELS.items():
                model=root/'model'/key/'Snowberry.glb'
                model.parent.mkdir(parents=True)
                model.write_bytes(b'glTF'+key.encode())
                (root/(stem+'.glb')).write_bytes(model.read_bytes())
                (model.parent/'other.png').write_bytes(b'not part of the build')
            bundle_models(root,root)
            with ZipFile(root/'Snowberry-Source-Models.zip') as z:
                self.assertEqual(z.comment,b'commit')
                self.assertEqual(len(z.namelist()),len(MODELS)+2)
                text=z.read('Snowberry-Source/SHA256SUMS.txt').decode()
                self.assertNotIn('other.png',text)
                for key in MODELS:
                    self.assertIn(f'  build/model/{key}/Snowberry.glb',text)
            (root/'Snowberry.glb').write_bytes(b'glTFdifferent')
            with self.assertRaisesRegex(ValueError,'mismatch'):
                bundle_models(root,root)

    def test_no_replacement_even_when_linking_is_unavailable(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            a, b = folder/'a', folder/'b'
            a.write_bytes(b'new')
            b.write_bytes(b'keep')
            with self.assertRaises(FileExistsError):
                stage_immutable(a, b)
            with patch('release.os.link', side_effect=OSError(errno.EPERM, 'unsupported')):
                with self.assertRaises(FileExistsError):
                    stage_immutable(a, b)
            self.assertEqual(a.read_bytes(), b'new')
            self.assertEqual(b.read_bytes(), b'keep')
            with self.assertRaises(ValueError):
                stage_immutable(folder, folder/'directory')


if __name__ == '__main__':
    unittest.main()
