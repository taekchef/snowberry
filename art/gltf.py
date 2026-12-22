"""Export the procedural rig to a texture-free, portable glTF 2.0 binary.

Blender materials stay in the .blend. The real-time scene uses vertex pigments,
flat face paint and the same animated pivots. Skin weights follow the soft leg
hooks. Each clip has an extra key for the loop boundary or last held pose.
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import struct
import sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from body import FOOT
from face import IRIS_X, IRIS_Z, front
from character import Flurry
from motion import Pose, performance
from rig import Rig
from build import OUTFITS


def pad(data, char=b'\0'):
    return data+char*((-len(data))%4)


def trs(matrix):
    loc, q, scale = matrix.decompose()
    return tuple(loc), (q.x,q.y,q.z,q.w), tuple(scale)


TRS = ('translation','rotation','scale')


class BinaryScene:
    def __init__(self, costume):
        self.data = bytearray()
        self.doc = {
            'asset':{'version':'2.0', 'generator':'Snowberry · Flurry / '+costume,
                     'copyright':'Unofficial fan work. Character rights remain with their respective owners.'},
            'extensionsUsed':['KHR_materials_unlit'],
            'scene':0, 'scenes':[{'nodes':[0], 'name':'Snowberry · '+costume}],
            'nodes':[{'name':'Y up', 'rotation':[-math.sqrt(.5),0,0,math.sqrt(.5)]}],
            'materials':[], 'meshes':[], 'skins':[], 'animations':[],
            'accessors':[], 'bufferViews':[], 'buffers':[],
            'extras':{'outfit':costume, 'fps':20}
        }
        self.bank = {}
        self.materials = {}
        for name,col in [('Cotton',.8),('Ink',1.),('Velvet',.83),('Knit',.93),('Polish',.39)]:
            if name=='Knit' and costume!='daisy':
                continue
            part={'name':name, 'doubleSided':True, 'pbrMetallicRoughness':{
                'metallicFactor':0., 'roughnessFactor':col}}
            if name=='Ink':
                part['extensions']={'KHR_materials_unlit':{}}
            self.materials[name]=self.append('materials',part)

    def append(self, which, row):
        self.doc[which].append(row)
        return len(self.doc[which])-1

    def store(self, a, kind, component=5126, target=None, normalized=False, bounds=False):
        fmt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[component]
        arr=np.ascontiguousarray(a,dtype=fmt)
        size={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[kind]
        assert arr.size % size == 0
        raw=arr.tobytes()
        # Share repeated time inputs and other short tracks.
        key=(raw,kind,component,normalized,bounds) if target is None else None
        if key is not None and key in self.bank:
            return self.bank[key]
        view={'buffer':0, 'byteOffset':len(self.data), 'byteLength':len(raw)}
        if target:
            view['target']=target
        self.data.extend(pad(raw))
        accessor={'bufferView':self.append('bufferViews',view),'componentType':component,
                  'type':kind,'count':int(arr.size//size)}
        if normalized:
            accessor['normalized']=True
        if bounds:
            vals=arr.reshape(-1,size)
            accessor['min']=vals.min(axis=0).tolist()
            accessor['max']=vals.max(axis=0).tolist()
        idx=self.append('accessors',accessor)
        if key is not None:
            self.bank[key]=idx
        return idx

    def save(self, file):
        self.doc['buffers']=[{'byteLength':len(self.data)}]
        desc=pad(json.dumps(self.doc,ensure_ascii=False,allow_nan=False,
                           separators=(',',':')).encode('utf-8'),b' ')
        size=28+len(desc)+len(self.data)
        file.parent.mkdir(parents=True,exist_ok=True)
        with file.open('wb') as out:
            out.write(struct.pack('<4sIII4s',b'glTF',2,size,len(desc),b'JSON'))
            out.write(desc)
            out.write(struct.pack('<I4s',len(self.data),b'BIN\0'))
            out.write(self.data)
        print(file, size, 'bytes,', len(self.doc['meshes']), 'meshes,',
              len(self.doc['animations']), 'clips')


def control_parent(obj, ids):
    """Return the closest animated ancestor and transform of intervening empties."""
    basis=Matrix.Identity(4)
    node=obj.parent
    while node is not None and node not in ids:
        basis=node.matrix_basis@basis
        node=node.parent
    return ids.get(node,0),basis


def hierarchy(scene, rig):
    ids={obj:i+1 for i,obj in enumerate(rig.controls)}
    tracks=[]
    parents=[]
    for ctrl in rig.controls:
        parent,base=control_parent(ctrl,ids)
        idx=scene.append('nodes',{'name':ctrl.name,**dict(zip(TRS,trs(base@ctrl.matrix_basis)))})
        parents.append((idx,parent))
        tracks.append((ctrl,base))
        assert idx==ids[ctrl]
    for idx,parent in parents:
        scene.doc['nodes'][parent].setdefault('children',[]).append(idx)
    return ids,tracks


def geom(mesh, mat, matrix):
    """Collapse unanimated pivots, preserving authored vertex pigment."""
    n=len(mesh.vertices)
    p=np.empty(3*n,np.float32)
    normal=np.empty_like(p)
    mesh.vertices.foreach_get('co',p)
    mesh.vertices.foreach_get('normal',normal)
    affine=np.asarray(matrix,dtype=np.float32)
    xyz=p.reshape(n,3)@affine[:3,:3].T + affine[:3,3]
    normals=normal.reshape(n,3)@np.linalg.inv(affine[:3,:3])
    norms=np.linalg.norm(normals,axis=1)
    normals[norms<1e-7]=[0,0,1]
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    attr=mesh.color_attributes.get('Pigment')
    if attr is not None and attr.domain=='POINT':
        col=np.empty(n*4,np.float32)
        attr.data.foreach_get('color',col)
        col=col.reshape(n,4)
        # Premix the feathered edge of mint brows and cheek patches with
        # the underlying snow-white fleece. This keeps them opaque and
        # avoids alpha sorting artefacts when orbiting the exported GLB.
        if np.any(col[:,3] < 1):
            a = col[:,3:4]
            col[:,:3] = col[:,:3]*a + (1-a)*np.array([1., .896, .864],np.float32)
            col[:,3] = 1.
    else:
        col=np.broadcast_to(np.array(mat.diffuse_color,dtype=np.float32),(n,4))
    col=np.rint(np.clip(col,0,1)*65535).astype(np.uint16)
    mesh.calc_loop_triangles()
    triangles=np.empty(len(mesh.loop_triangles)*3,dtype=np.int32)
    mesh.loop_triangles.foreach_get('vertices',triangles)
    return xyz,normals,col,triangles


def wide_eye_lift(vertices, side):
    """Resample the painted ring against the head for upward and downward views."""
    samples=[]
    for x, _, z in vertices:
        dz = -.185 * side * float(x)
        x, z = side*IRIS_X+float(x), IRIS_Z+float(z)
        y = front(x, z)
        hi, lo = front(x, z+dz)-y, front(x, z-dz)-y
        # The shader interpolates the three surface samples as a quadratic.
        samples.append((dz, (hi-lo)*.5, (hi+lo)*.5))
    return np.asarray(samples, dtype=np.float32)


def geometry(scene, rig, ids):
    m=rig.f.m
    ink={m[k] for k in ('dark','glass','catch','iris','mint','lip','frown','mouth','tongue')}
    fur={m[k] for k in ('face','inner','mitten','cream')}
    knitted={m['knit'],m['sleeve']}
    shiny={m['red'],m['china'],m['gold']}
    groups=defaultdict(list)
    for obj in bpy.context.scene.objects:
        for mod in obj.modifiers:
            if mod.type=='SUBSURF':
                mod.levels=min(mod.levels,1)
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    for obj in sorted(bpy.context.scene.objects,key=lambda x:x.name):
        if obj.type not in ('MESH','CURVE'):
            continue
        parent,base=control_parent(obj,ids)
        assert parent!=0, obj.name
        evaluated=obj.evaluated_get(deps)
        mesh=evaluated.to_mesh()
        mat=obj.data.materials[0]
        kind=('Ink' if mat in ink else 'Velvet' if mat in fur else 'Knit' if mat in knitted
              else 'Polish' if mat in shiny else 'Cotton')
        if obj.name.startswith('Belly and feet'):
            parent=-1
        part=geom(mesh,mat,base@obj.matrix_basis)
        evaluated.to_mesh_clear()
        groups[parent,kind].append(part)
    sections=defaultdict(list)
    for (parent,kind),pieces in groups.items():
        offset=0
        elements=[]
        for xyz,_,_,indices in pieces:
            elements.append(indices+offset)
            offset+=len(xyz)
        xyz,normal,colors=(np.concatenate([g[i] for g in pieces],axis=0) for i in range(3))
        types=5123 if offset<65535 else 5125
        attributes={'POSITION':scene.store(xyz,'VEC3',target=34962,bounds=True),
                    'NORMAL':scene.store(normal,'VEC3',target=34962),
                    'COLOR_0':scene.store(colors,'VEC4',5123,34962,normalized=True)}
        if parent>=0 and scene.doc['nodes'][parent]['name'].startswith('CTRL · startled eye'):
            side=1 if scene.doc['nodes'][parent]['name'].endswith('.001') else -1
            samples=wide_eye_lift(xyz,side)
            attributes['_LID_PITCH']=scene.store(samples,'VEC3',target=34962)
        if parent==-1:
            def smooth(x):
                v=np.clip(x,0.,1.)
                return v*v*(3-2*v)
            weights=np.zeros((len(xyz),4),np.float32)
            joints=np.zeros((len(xyz),4),np.uint8)
            for i,s in enumerate((-1,1),1):
                k=smooth((.562-xyz[:,2])/.413)*smooth((xyz[:,0]*s+.04)/.22)
                weights[:,i]=k
                joints[k>0,i]=i
            weights[:,0]=np.maximum(0.,1-weights.sum(axis=1))
            weights/=weights.sum(axis=1,keepdims=True)
            attributes['JOINTS_0']=scene.store(joints,'VEC4',5121,34962)
            attributes['WEIGHTS_0']=scene.store(weights,'VEC4',target=34962)
        sections[parent].append({'attributes':attributes, 'material':scene.materials[kind],
            'indices':scene.store(np.concatenate(elements),'SCALAR',types,34963)})
    for parent,primitives in sections.items():
        if parent==-1:
            # This root mesh is skinned using the already animated foot pivots.
            mats=[Matrix.Identity(4)]+[Matrix.Translation(Vector(
                (-s*FOOT[0],-FOOT[1],-FOOT[2]))) for s in (-1,1)]
            inverse=np.array([np.asarray(mat).T for mat in mats],dtype=np.float32)
            skin=scene.append('skins',{'joints':[ids[rig.f.body]]+[ids[o] for o in rig.f.feet],
                      'skeleton':ids[rig.f.body], 'inverseBindMatrices':scene.store(inverse,'MAT4')})
            parent=scene.append('nodes',{'name':'Feet and belly','skin':skin})
            scene.doc['scenes'][0]['nodes'].append(parent)
        node=scene.doc['nodes'][parent]
        node['mesh']=scene.append('meshes',{'name':node['name'],'primitives':primitives})


def animation(scene, rig, tracks, states):
    for state in states:
        name,n=state['id'],state['frames']
        samples=[]
        poses=performance(state)
        for sample in poses+[poses[0] if state.get('loop',True) else poses[-1]]:
            rig.apply(sample)
            samples.append([trs(base@o.matrix_basis) for o,base in tracks])
        clip={'name':name,'channels':[],'samplers':[],
              'extras':{'label':state['action'],'frames':n,'loop':state.get('loop',True)}}
        for i,track in enumerate(tracks):
            for col,prop in enumerate(TRS):
                values=np.array([s[i][col] for s in samples],dtype=np.float32)
                default=np.asarray(scene.doc['nodes'][i+1][prop])
                if np.abs(values-default).max()<1e-6:
                    continue
                if prop=='rotation':
                    for j in range(1,len(values)):
                        if values[j-1]@values[j]<0:
                            values[j]*=-1
                keep=np.ones(n+1,dtype=bool)
                diff=np.any(values[1:]!=values[:-1],axis=1)
                keep[1:-1]=diff[:-1]|diff[1:]
                times=np.flatnonzero(keep).astype(np.float32)/20.
                mode='STEP' if prop=='scale' and values.min()<.001 else 'LINEAR'
                clip['channels'].append({'sampler':len(clip['samplers']),
                                         'target':{'node':i+1,'path':prop}})
                clip['samplers'].append({'input':scene.store(times,'SCALAR',bounds=True),
                              'output':scene.store(values[keep],'VEC4' if col==1 else 'VEC3'),
                              'interpolation':mode})
        scene.append('animations',clip)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--costume',choices=OUTFITS,default='berry')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model=Flurry(args.costume)
    rig=Rig(model)
    rig.apply(Pose())
    states=json.loads(Path(__file__).with_name('states.json').read_text(encoding='utf-8'))
    states+=json.loads(Path(__file__).with_name('reactions.json').read_text(encoding='utf-8'))
    scene=BinaryScene(args.costume)
    ids,tracks=hierarchy(scene,rig)
    geometry(scene,rig,ids)
    animation(scene,rig,tracks,states)
    scene.save(args.out.resolve()/'Snowberry.glb')


if __name__=='__main__':
    main()
