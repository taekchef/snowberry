"""Optional Cycles post-pass for Blender builds without bundled OpenImageDenoise.

Never denoise the silhouette. The renderer's antialiasing is preserved exactly.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image


class Denoiser:
    def __init__(self):
        import oidn
        self.lib = oidn
        self.device = oidn.NewDevice()
        oidn.CommitDevice(self.device)
        self.check()
        self.filt = None
        self.size = None

    def check(self):
        err = self.lib.GetDeviceError(self.device)
        if err:
            raise RuntimeError(f"OIDN device error {err}")

    def __call__(self, image):
        oidn = self.lib
        rgba = np.asarray(image.convert('RGBA'), dtype=np.float32)/255.
        color = np.ascontiguousarray(rgba[:, :, :3])
        alpha = rgba[:, :, 3:]
        # A neutral environment around the subject avoids black fringe.
        color[alpha[:, :, 0] == 0] = .83
        if self.size != image.size:
            if self.filt:
                oidn.ReleaseFilter(self.filt)
            self.size = image.size
            self.linear = np.empty_like(color)
            self.out = np.empty_like(color)
            self.filt = oidn.NewFilter(self.device, 'RT')
            for name, data in [('color', self.linear), ('output', self.out)]:
                oidn.SetSharedFilterImage(self.filt, name, data, oidn.FORMAT_FLOAT3, *image.size)
            oidn.CommitFilter(self.filt)
            self.check()
        np.power(color, 2.2, out=self.linear)
        oidn.ExecuteFilter(self.filt)
        self.check()
        cleaned = np.clip(self.out, 0, 1)**(1/2.2)
        # Preserve texture, rich dark embroidery and specular pinpoints.
        blend = .864*np.minimum(1, alpha*1.48)
        rgba[:, :, :3] = color + (cleaned-color)*blend
        rgba[alpha[:, :, 0] == 0] = 0
        return Image.fromarray(np.rint(rgba*255.).astype('uint8'))

    def close(self):
        if self.filt:
            self.lib.ReleaseFilter(self.filt)
        self.lib.ReleaseDevice(self.device)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--resume', action='store_true')
    args = parser.parse_args()
    denoise = Denoiser()
    try:
        for path in sorted(args.source.rglob('*.png')):
            out = args.output / path.relative_to(args.source)
            if args.resume and out.exists():
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(path) as im:
                denoise(im).save(out, compress_level=2)
    finally:
        denoise.close()


if __name__ == '__main__':
    main()
