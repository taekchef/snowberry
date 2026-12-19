"""Interoperability with the Python writer, including padded masks and alpha."""
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from formats import ani,cur


@unittest.skipUnless(shutil.which('node'),'Optional Node.js cross-check')
class WebEncoder(unittest.TestCase):
    def test_same_bytes(self):
        # Deliberately include widths on both sides of a mask row boundary.
        sizes=(1,23,32,33,48,64,96,255,256)
        expected=[]
        for i in range(4):
            planes={}
            anchors={}
            for n in sizes:
                values=((np.arange(n*n*4,dtype=np.uint32)*19+17*i)%256).astype(np.uint8)
                values[3::28]=0
                planes[n]=Image.fromarray(values.reshape(n,n,4))
                anchors[n]=(n//2,n-1)
            expected.append(cur(planes,anchors))
        result=subprocess.check_output(['node','-e',"""
          const enc=require('./web/cursor-encode.js');
          const assert=require('node:assert/strict');
          const edges=[1,23,32,33,48,64,96,255,256];
          const frames=[0,1,2,3].map(i=>enc.cur(edges.map(n=>{
            const data=new Uint8ClampedArray(n*n*4);
            for (let j=0;j<data.length;j++) data[j]=(j*19+17*i)%256;
            for (let j=3;j<data.length;j+=28) data[j]=0;
            return {size:n, x:n>>1, y:n-1, data};
          })));
          assert.throws(()=>enc.ani(frames,0));
          assert.throws(()=>enc.ani([frames[0]]));
          assert.throws(()=>enc.cur([{size:4,x:4,y:1,data:new Uint8Array(64)}]));
          assert.throws(()=>enc.cur([{size:4,x:1,y:1,data:new Uint8Array(32)}]));
          process.stdout.write(enc.ani(frames,2));
        """],cwd=ROOT)
        self.assertTrue(ani(expected,2)==result,'CUR or ANI writer discrepancy')


if __name__=='__main__':
    unittest.main()
