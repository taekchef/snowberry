"""Exercise the standalone Linux workshop writer in Node, Python and libXcursor."""
import configparser
import ctypes as C
from ctypes.util import find_library
import gzip
import json
from pathlib import Path
import shutil
from struct import pack_into, unpack_from
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from linux import ALIASES, xcursor
from theme import SIZES, STATES, points

FOLDER = 'Snowberry-Workshop'
NODE = shutil.which('node')
LIBRARY = find_library('Xcursor') if sys.platform.startswith('linux') else None
# Non-integral millisecond intervals use clips with incomplete thirds too.
CASES = [(s['id'], *[(1, 3), (7, 2), (8, 3), (10, 4), (9, 6)][i % 5], points(s['id']))
         for i, s in enumerate(STATES)]


def node(script, *args):
    subprocess.run([NODE, '-e', script, *map(str, args)], cwd=ROOT, check=True,
                   input=json.dumps(CASES), text=True, timeout=90)


def expected_cursor(count, ticks, tips):
    """Use the Python writer, replacing only the variable frame delays."""
    sizes = {}
    for n in SIZES:
        pixels = np.arange(n*n*4, dtype=np.uint32)
        pattern = pixels*29 + (pixels//(n*4))*13 + n
        frames = np.stack([((pattern+37*i) % 256).astype(np.uint8).reshape(n, n, 4) for i in range(count)])
        frames[:, 0, :3] = [[255, 23, 17, 0], [255, 128, 1, 128], [1, 7, 61, 255]]
        sizes[n] = frames, tips[n], 0 if count == 1 else 50
    data = bytearray(xcursor(sizes))
    end = [round(i*ticks*1000/60) for i in range(count+1)]
    delays = [b-a for a, b in zip(end, end[1:])] if count > 1 else [0]
    for i in range(len(SIZES)*count):
        offset = unpack_from('<I', data, 16+12*i+8)[0]
        pack_into('<I', data, offset+32, delays[i % count])
    return data


class Image(C.Structure):
    _fields_ = [(name, C.c_uint32) for name in ('version', 'size', 'width', 'height', 'xhot', 'yhot', 'delay')]
    _fields_ += [('pixels', C.POINTER(C.c_uint32))]


class Images(C.Structure):
    _fields_ = [('count', C.c_int), ('images', C.POINTER(C.POINTER(Image))), ('name', C.c_char_p)]


@unittest.skipUnless(NODE, 'Node with CompressionStream is optional')
class WorkshopLinux(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        supported = subprocess.run([NODE, '-e', "process.exit(typeof CompressionStream==='function'?0:1)"])
        if supported.returncode:
            raise unittest.SkipTest('This Node build lacks CompressionStream')
        temp = TemporaryDirectory(prefix='snowberry-web-xcursor-')
        cls.addClassCleanup(temp.cleanup)
        cls.directory = Path(temp.name)
        node("""
          const fs=require('node:fs'), assert=require('node:assert/strict');
          globalThis.Snowberry={testMarker:42};
          require('./web/xcursor-encode.js');
          assert.equal(Snowberry.testMarker,42);
          (async()=>{
            for (const [role,count,jiffies,tips] of JSON.parse(fs.readFileSync(0,'utf8'))) {
              const frames=Array.from({length:count},(_,i)=>{
                const sizes=i%2?[96,48,64,32]:[32,64,48,96];
                return sizes.map(n=>{
                  // Include unaligned subarrays to catch accidental use of a backing buffer.
                  const data=new Uint8ClampedArray(n*n*4+17).subarray(7,7+n*n*4);
                  for (let p=0;p<data.length;p++) data[p]=(p*29+Math.floor(p/(4*n))*13+n+37*i)%256;
                  data.set([255,23,17,0,255,128,1,128,1,7,61,255]);
                  return {size:n,x:tips[n][0],y:tips[n][1],data};
                });
              });
              const bytes=await Snowberry.xcursor.encode({frames,role,jiffies});
              assert(bytes instanceof Uint8Array);
              fs.writeFileSync(process.argv[1]+'/'+role+'.tar.gz',bytes);
            }
          })().catch(e=>{console.error(e);process.exitCode=1;});
        """, cls.directory)

    def test_archive_and_pixels(self):
        for role, count, ticks, tips in CASES:
            path = self.directory/(role+'.tar.gz')
            tar = gzip.decompress(path.read_bytes())
            self.assertEqual(len(tar) % 512, 0)
            self.assertEqual(tar[-1024:], bytes(1024))
            with tarfile.open(path, 'r:gz') as package:
                cursors = FOLDER+'/cursors'
                links = [cursors+'/'+alias for alias in ALIASES.get(role, '').split()]
                files = [FOLDER+'/index.theme', cursors+'/'+role]
                self.assertCountEqual(package.getnames(), [FOLDER, cursors, *files, *links])
                for item in package:
                    self.assertEqual((item.uid, item.gid, item.mtime), (0, 0, 0))
                    if item.name in links:
                        self.assertTrue(item.issym())
                        self.assertEqual((item.linkname, item.size), (role, 0))
                    elif item.name in files:
                        self.assertTrue(item.isfile())
                        self.assertEqual(item.mode & 0o111, 0)
                    else:
                        self.assertTrue(item.isdir())
                config = configparser.ConfigParser()
                config.read_string(package.extractfile(files[0]).read().decode())
                self.assertEqual(config['Icon Theme']['Name'], 'Snowberry Workshop')
                self.assertEqual(config['Icon Theme']['Inherits'], 'Adwaita')
                cursor = package.extractfile(files[1]).read()
                self.assertTrue(cursor == expected_cursor(count, ticks, tips), f'{role} pixels, timing or hotspots')

    @unittest.skipUnless(LIBRARY, 'Native Linux cursor loader is optional')
    def test_native_all_aliases(self):
        library = C.CDLL(LIBRARY)
        read = library.XcursorFilenameLoadImages
        read.restype, read.argtypes = C.POINTER(Images), (C.c_char_p, C.c_int)
        free = library.XcursorImagesDestroy
        free.restype, free.argtypes = None, (C.POINTER(Images),)
        # Merge the separate role exports into one local theme.
        for role, count, ticks, tips in CASES:
            with tarfile.open(self.directory/(role+'.tar.gz'), 'r:gz') as package:
                package.extractall(self.directory, filter='data')
            data = expected_cursor(count, ticks, tips)
            for filename in [role, *ALIASES.get(role, '').split()]:
                path = self.directory/FOLDER/'cursors'/filename
                for slot, n in enumerate(SIZES):
                    handle = read(bytes(path), n)
                    self.assertTrue(handle, (filename, n))
                    try:
                        self.assertEqual(handle.contents.count, count)
                        for i in range(count):
                            frame = handle.contents.images[i].contents
                            start = unpack_from('<I', data, 16+12*(slot*count+i)+8)[0]
                            delay = unpack_from('<I', data, start+32)[0]
                            self.assertEqual((frame.size, frame.width, frame.height, frame.xhot, frame.yhot, frame.delay),
                                             (n, n, n, *tips[n], delay))
                            argb = np.ctypeslib.as_array(frame.pixels, shape=(n*n,))
                            expected = np.frombuffer(data, '<u4', n*n, start+36)
                            self.assertTrue(np.array_equal(argb, expected), (filename, n, i))
                    finally:
                        free(handle)

    def test_invalid_inputs_and_script_tag(self):
        node("""
          const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
          const sandbox={TextEncoder,CompressionStream,Blob,Response};
          vm.runInNewContext(fs.readFileSync('web/xcursor-encode.js','utf8'),sandbox);
          const {encode}=sandbox.Snowberry.xcursor;
          const frame=[32,48,64,96].map(n=>({size:n,x:0,y:n-1,data:new Uint8Array(n*n*4)}));
          const good={role:'text',frames:[frame]};
          (async()=>{
            assert.equal((await encode(good))[0],0x1f);
            for (const role of ['','../arrow','/tmp','constructor','__proto__','toString','a/b',['arrow']]) {
              await assert.rejects(encode({...good,role}));
            }
            for (const jiffies of [-1,0,1,2.5,5,7,NaN,'3']) await assert.rejects(encode({...good,jiffies}));
            for (const frames of [null,[],[[]],[frame.slice(1)],[[frame[0],...frame.slice(0,3)]]]) {
              await assert.rejects(encode({...good,frames}));
            }
            for (const change of [{x:32},{y:-1},{x:.1},{size:24},{x:1},{data:new Uint8Array(3)},
                                   {data:new Int8Array(4096)},{data:new Float32Array(4096)}]) {
              const second=[{...frame[0],...change},...frame.slice(1)];
              await assert.rejects(encode({...good,frames:[frame,second]}));
            }
            sandbox.CompressionStream=undefined;
            await assert.rejects(encode(good),/CompressionStream/);
          })().catch(e=>{console.error(e);process.exitCode=1;});
        """)


if __name__ == '__main__':
    unittest.main()
