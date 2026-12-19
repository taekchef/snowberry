"""Read browser-generated ZIPs with Python, exercising stored and deflated data."""
from io import BytesIO
from pathlib import Path
import shutil
import subprocess
import unittest
from zipfile import ZipFile


@unittest.skipUnless(shutil.which('node'),'Optional Node.js browser ZIP check')
class WebArchive(unittest.TestCase):
    def test_unicode_and_storage(self):
        script=r"""
const Zip=require('./web/zip.js')
const assert=require('node:assert')
;(async()=>{
  const pack=new Zip()
  await pack.add('demo/先读我.txt',new TextEncoder().encode('测试中文'.repeat(128)))
  globalThis.CompressionStream=undefined
  await pack.add('demo/second.dat',new Uint8Array([2,0,33,255]))
  await pack.add('demo/empty',new Uint8Array())
  for (const name of ['demo/second.dat','../a','demo/../../bad','C:/dir','/a','a\\b']) {
    await assert.rejects(pack.add(name,new Uint8Array()))
  }
  process.stdout.write(new Uint8Array(await pack.finish().arrayBuffer()))
})()
"""
        node=shutil.which('node')
        if int(subprocess.check_output([node,'-p','process.versions.node.split(".")[0]']))<18:
            self.skipTest('Node.js 18 or above needed for Blob')
        archive=subprocess.check_output([node,'-e',script],cwd=Path(__file__).resolve().parents[1])
        with ZipFile(BytesIO(archive)) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.read('demo/先读我.txt'),('测试中文'*128).encode('utf8'))
            self.assertEqual(z.read('demo/second.dat'),bytes([2,0,33,255]))
            self.assertEqual(z.read('demo/empty'),b'')
            self.assertEqual(z.getinfo('demo/second.dat').compress_type,0)
