"""URL fingerprints on repeated, partial and full website builds."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'site'))
from asset_urls import art_revision, revision, stamp


class AssetURLTest(unittest.TestCase):
    def test_rebuild(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            files={
                'app.js': "import {draw} from './motion.js';\nimport clips from './media/actions.js';\n",
                'motion.js': 'export function draw(){}',
                'media/actions.js': 'export default []',
                'media/berry/scene.js': 'scene()',
                'style.css': 'body{}',
                'index.html': '<html lang="zh-Hans"><script src="app.js"></script>'
                              '<a href="https://example.org/movie.mp4">video</a>'
                              '<img src="media/berry/cover.webp"></html>',
                'studio.html': '<html lang="zh-CN"><link rel="stylesheet" href="style.css"></html>',
                'media/berry/cover.webp': 'cover',
            }
            def build():
                for name, text in files.items():
                    path=root/name
                    path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_text(text,encoding='utf-8')
                stamp(root)
                return {name:(root/name).read_text('utf-8') for name in files}

            first=build()
            original_media=art_revision(root)
            self.assertIn('app.js?v='+revision(root/'app.js'), first['index.html'])
            self.assertIn('motion.js?v='+revision(root/'motion.js'), first['app.js'])
            self.assertIn('data-media="'+original_media+'"', first['studio.html'])
            self.assertIn('cover.webp?v='+original_media, first['index.html'])
            self.assertIn('https://example.org/movie.mp4"', first['index.html'])
            self.assertEqual(first,build())

            files['motion.js']+=';'
            second=build()
            self.assertNotEqual(first['app.js'],second['app.js'])
            self.assertNotEqual(first['index.html'],second['index.html'])
            self.assertEqual(first['studio.html'],second['studio.html'])
            self.assertEqual(original_media,art_revision(root))

            files['media/berry/scene.js']='updated()'
            third=build()
            self.assertNotEqual(second['index.html'],third['index.html'])
            self.assertNotEqual(second['studio.html'],third['studio.html'])
            self.assertNotEqual(original_media,art_revision(root))


if __name__=='__main__':
    unittest.main()
