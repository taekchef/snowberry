"""Read mesh buffers from local Snowberry GLBs for geometry diagnostics."""
import json
import struct

import numpy as np


def read_glb(path):
    buf = path.read_bytes()
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", buf)
    if (magic, version, size, kind) != (b"glTF", 2, len(buf), b"JSON"):
        raise ValueError(f"Invalid GLB header in {path}")
    doc = json.loads(buf[20:20+n])
    data = memoryview(buf)[28+n:]
    if struct.unpack_from("<I4s", buf, 20+n) != (len(data), b"BIN\0"):
        raise ValueError(f"Invalid GLB buffer in {path}")

    def read(i):
        a = doc["accessors"][i]
        v = doc["bufferViews"][a["bufferView"]]
        dtype = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]])
        cols = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        stride = v.get("byteStride", cols*dtype.itemsize)
        pos = a.get("byteOffset", 0)
        start = v.get("byteOffset", 0)
        if (v.get("buffer", 0) != 0 or start < 0 or start + v["byteLength"] > len(data)
                or pos < 0 or a["count"] < 1 or stride < cols*dtype.itemsize
                or pos + (a["count"]-1)*stride + cols*dtype.itemsize > v["byteLength"]):
            raise ValueError(f"Invalid buffer bounds for accessor {i}")
        values = np.ndarray((a["count"], cols), dtype, data, start+pos,
                            strides=(stride, dtype.itemsize))
        if not np.isfinite(values).all():
            raise ValueError(f"Non-finite data in accessor {i}")
        return values

    return doc, read


def mesh(doc, read, node, material):
    primitives = doc["meshes"][node["mesh"]]["primitives"]
    part, = (p for p in primitives if doc["materials"][p["material"]]["name"] == material)
    if part.get("mode", 4) != 4:
        raise ValueError("Expected indexed triangles")
    xyz = read(part["attributes"]["POSITION"]).astype(float)
    indices = read(part["indices"])
    if xyz.shape[1] != 3 or indices.shape[1] != 1 or indices.dtype.kind != 'u':
        raise ValueError("Expected 3D positions and unsigned indices")
    triangles = indices.reshape(-1, 3).astype(int)
    if triangles.max() >= len(xyz):
        raise ValueError("Triangle outside the vertex buffer")
    return xyz, triangles, part["attributes"]
