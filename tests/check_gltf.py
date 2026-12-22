"""Read the binary scene independently and compare it with the source motion."""
import json
from pathlib import Path
import struct
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'art'))
from motion import pose


def quaternion(rx,ry,rz):
    a,b,c=np.cos(np.asarray((rx,ry,rz))/2)
    x,y,z=np.sin(np.asarray((rx,ry,rz))/2)
    return np.array((x*b*c-a*y*z, a*y*c+x*b*z, a*b*z-x*y*c, a*b*c+x*y*z))


def check_eyes(name, poses, values):
    """Exactly one eyelid per side. An anxious blink must not turn into a smile."""
    kinds = ('open eye', 'worried eye', 'startled eye', 'lowered eyelid',
             'sleeping eye', 'squeezed eye', 'laughing eye', 'scowl')
    for side, (suffix, attr) in enumerate((('', 'blink_l'), ('.001', 'blink_r'))):
        keys = [key+suffix for key in kinds[:-1]] + ['scowl '+str(side)]
        scales = np.stack([values('CTRL · '+key, 'scale') for key in keys],axis=1)
        stars = values('CTRL · starlight '+str(side), 'scale')[:,0]>.5
        glance = values('CTRL · glance'+suffix, 'scale')[:,0]>.5
        assert np.array_equal(stars, [p.twinkle for p in poses])
        assert (stars != glance).all(), (name,attr,'double catchlight')
        active = scales[:,:,0] > .5
        assert np.allclose(scales, np.where(active[:,:,None], 1., .00001), atol=.0001)
        assert (active.sum(axis=1)==1).all(), (name, attr, 'overlapping or missing eyelids')
        shown = [kinds[i] for i in active.argmax(axis=1)]
        for j, (p, actual) in enumerate(zip(poses, shown)):
            closed = getattr(p, attr)
            if closed >= .785:
                expected = 'squeezed eye' if p.squeeze else 'sleeping eye' if p.sleep else 'laughing eye'
            elif closed >= .34:
                expected = 'lowered eyelid'
            elif p.startled:
                expected = 'startled eye'
            elif p.scowl:
                expected = 'scowl'
            elif p.worry > .52:
                expected = 'worried eye'
            else:
                expected = 'open eye'
            assert actual==expected, (name, attr, j, actual, expected)
        if name in ('unavailable', 'no-drop'):
            assert 'worried eye' in shown and 'laughing eye' not in shown, (name, attr)


def check_head_sections(vertices, indices):
    """Measure the exported head in its own coordinates, excluding ears and ink."""
    faces = indices.reshape(-1, 3).astype(np.int64)
    # Every undirected edge has two incident faces with opposite winding.
    # A ray near the axis can pass through even a subpixel open polar ring.
    edges = np.stack((faces.ravel(), np.roll(faces, -1, axis=1).ravel()), axis=1)
    edge_id = np.sort(edges, axis=1) @ np.array([len(vertices), 1])
    pairs = edges[np.argsort(edge_id)].reshape(-1, 2, 2)
    assert np.array_equal(pairs[:, 0], pairs[:, 1, ::-1]), 'Open or misoriented head'
    assert len(np.unique(edge_id)) == len(pairs), 'Nonmanifold head'
    assert len(vertices) - len(pairs) + len(faces) == 2, 'Unexpected head topology'
    triangles = vertices[faces].astype(float)
    v0, v1, v2 = triangles.transpose(1, 0, 2)
    assert np.all(np.linalg.norm(np.cross(v1-v0, v2-v0), axis=1)>1e-12)
    scale = 100 / float(np.ptp(vertices[:, 0]))
    for name, z, expected in [
        ('crown', .96, (40.9, 18.4, 19.5)),
        ('forehead', .33, (84.7, 41.8, 45.8)),
        ('eyes', .07, (93.3, 45.3, 48.8)),
        ('cheeks', -.38, (99.6, 54.8, 46.0)),
        ('muzzle', -.46, (98.3, 55.8, 44.3)),
        ('chin', -.75, (82.3, 46.9, 33.4)),
    ]:
        # Intersect the triangle edges themselves. The rear cheek rises towards
        # the collar, so a single vertex ring does not describe a level section.
        above = triangles[:, :, 2] > z
        face, edge = np.nonzero(above != np.roll(above, -1, axis=1))
        start = triangles[face, edge]
        delta = triangles[face, (edge + 1) % 3] - start
        fraction = (z - start[:, 2]) / delta[:, 2]
        x, y = (start[:, :2] + fraction[:, None] * delta[:, :2]).T
        width, front, back = actual = scale * np.array([np.ptp(x), -y.min(), y.max()])
        np.testing.assert_allclose(actual, expected, rtol=0, atol=.1, err_msg=name)
        print(f'{name} z={z:.2f}: width {width:.1f}, front {front:.1f}, back {back:.1f}')


def check(file):
    blob=file.read_bytes()
    header=struct.unpack_from('<4sIII4s',blob)
    assert header[:3]==(b'glTF',2,len(blob)) and header[4]==b'JSON'
    end=20+header[3]
    doc=json.loads(blob[20:end])
    binary=memoryview(blob)[end+8:]
    assert struct.unpack_from('<I4s',blob,end)==(len(binary),b'BIN\0')
    assert doc['buffers']==[{'byteLength':len(binary)}]
    assert not doc.get('images') and not doc.get('textures')
    assert doc['extras']['outfit'] in ('berry', 'daisy', 'sailor', 'honey', 'lilac')
    nodes=doc['nodes']
    data=[]
    for attr in doc['accessors']:
        v=doc['bufferViews'][attr['bufferView']]
        assert v['byteOffset']%4==0
        columns={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[attr['type']]
        t={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[attr['componentType']]
        arr=np.frombuffer(binary,dtype=t,offset=v['byteOffset'],count=attr['count']*columns)
        assert arr.nbytes==v['byteLength']
        assert np.isfinite(arr).all()
        data.append(arr.reshape(-1,columns))
    seen=set()
    def walk(i):
        assert i not in seen
        seen.add(i)
        for child in nodes[i].get('children',[]):
            walk(child)
    for i in doc['scenes'][0]['nodes']:
        walk(i)
    assert len(seen)==len(nodes)
    controls={node['name']:i for i,node in enumerate(nodes)}
    neck=controls['CTRL · neck']
    assert neck in nodes[controls['CTRL · hips']]['children']
    assert controls['CTRL · head'] in nodes[neck]['children']
    faces=0
    for mesh in doc['meshes']:
        for p in mesh['primitives']:
            attrs={k:data[i] for k,i in p['attributes'].items()}
            count=len(attrs['POSITION'])
            assert all(len(v)==count for v in attrs.values())
            assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1.,atol=.001)
            ids=data[p['indices']]
            assert ids.max()<count and len(ids)%3==0
            faces+=len(ids)//3
            if 'WEIGHTS_0' in attrs:
                assert np.allclose(attrs['WEIGHTS_0'].sum(axis=1),1)
                assert attrs['JOINTS_0'].max()==2
    head = nodes[controls['CTRL · head']]
    surface, = doc['meshes'][head['mesh']]['primitives']
    check_head_sections(data[surface['attributes']['POSITION']], data[surface['indices']])
    assert len(doc['skins'])==1 and len(doc['skins'][0]['joints'])==3
    states=json.loads((ROOT/'art/states.json').read_text(encoding='utf-8'))
    states+=json.loads((ROOT/'art/reactions.json').read_text(encoding='utf-8'))
    total=0
    assert len(doc['animations'])==len(states)
    for clip,state in zip(doc['animations'],states):
        n=state['frames']
        loop=state.get('loop',True)
        assert clip['extras']['loop']==loop
        assert clip['name']==state['id'] and clip['extras']['frames']==n
        frames=np.arange(n)/20
        curves={}
        for ch in clip['channels']:
            target=ch['target']
            sampler=clip['samplers'][ch['sampler']]
            times=data[sampler['input']][:,0]
            values=data[sampler['output']]
            assert times[0]==0 and abs(times[-1]-n/20)<.0001
            assert len(times)==len(values) and all(np.diff(times)>0)
            if target['path']=='rotation':
                assert np.allclose(np.linalg.norm(values,axis=1),1,atol=.0001)
                if loop:
                    assert abs(values[0]@values[-1])>.99999
            else:
                if loop:
                    assert np.allclose(values[0],values[-1],atol=.0001)
            if not loop:
                final=np.searchsorted(times,frames[-1]+1e-6,side='right')-1
                assert np.allclose(values[final],values[-1],atol=.0001)
            # All nonconstant intervals have a key at every 20 Hz sample.
            prev=np.searchsorted(times,frames+1e-6,side='right')-1
            curves[nodes[target['node']]['name'],target['path']]=values[prev]
        def values(name,kind):
            if (name,kind) in curves:
                return curves[name,kind]
            val=next(x[kind] for x in nodes if x['name']==name)
            return np.tile(val,(n,1))
        poses=[pose(state['id'],j/n) for j in range(n)]
        stretch=np.array([s.squash**.2 for s in poses])
        skull=values('CTRL · hips','scale')*values('CTRL · neck','scale')
        expected=np.column_stack((stretch**-.32,stretch**-.15,stretch))
        assert np.allclose(skull,expected,atol=1e-5), state['id']
        neck_z=[1.607+.009*(p.happy+p.oh)-p.neck_drop for p in poses]
        np.testing.assert_allclose(values('CTRL · neck','translation')[:,2],
                                   neck_z,atol=1e-5,err_msg=state['id'])
        check_eyes(state['id'], poses, values)
        jaws = sum((i+1)*(values('CTRL · chilled '+str(i), 'scale')[:,0]>.5)
                   for i in range(2))
        assert np.array_equal(jaws, [p.chatter for p in poses]), state['id']
        assert np.allclose(values('雪美 · Flurry','translation'),
                           [[s.dx,s.depth,s.jump] for s in poses],atol=1e-5)
        expected=[quaternion(s.pitch,s.tilt,s.yaw) for s in poses]
        dots=np.sum(values('CTRL · head','rotation')*expected,axis=1)
        assert np.abs(dots).min()>.99999
        expected=[quaternion(s.forward,s.lean,0.) for s in poses]
        dots=np.sum(values('CTRL · hips','rotation')*expected,axis=1)
        assert np.abs(dots).min()>.99999
        for node in nodes:
            if not node['name'].startswith('PROP · '):
                continue
            key=node['name'].split(' · ')[1]
            active=[s.props[key][2] if key in s.props else .00001 for s in poses]
            assert np.allclose(values(node['name'],'scale')[:,0],active,atol=.0001)
        total+=n
    print('OK:',file.name,doc['extras']['outfit'],len(states),'clips,',total,
          'poses,',faces,'triangles')


if __name__=='__main__':
    check(Path(sys.argv[1]))
