# Optional Windows-only read test. No registry, network or settings changes.
# Run with Windows PowerShell 5.1 or PowerShell 7 in a session permitting local scripts.
[CmdletBinding()]
param([string] $Folder = $PSScriptRoot)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$catalog = Get-Content -LiteralPath (Join-Path $Folder 'catalog.json') -Encoding UTF8 -Raw | ConvertFrom-Json
if (-not ('Snowberry.WinCursor' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;

namespace Snowberry {
    public static class WinCursor {
        [StructLayout(LayoutKind.Sequential)]
        struct Info {
            public int Icon;
            public uint HotX;
            public uint HotY;
            public IntPtr Mask;
            public IntPtr Color;
        }
        [StructLayout(LayoutKind.Sequential)]
        struct Bitmap {
            public int Type;
            public int Width;
            public int Height;
            public int WidthBytes;
            public ushort Planes;
            public ushort BitsPixel;
            public IntPtr Bits;
        }
        [DllImport("user32.dll", CharSet=CharSet.Unicode, ExactSpelling=true, SetLastError=true)]
        static extern IntPtr LoadCursorFromFileW(string path);
        [DllImport("user32.dll", SetLastError=true)]
        static extern bool GetIconInfo(IntPtr handle, out Info info);
        [DllImport("user32.dll")] static extern bool DestroyCursor(IntPtr cursor);
        [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr bitmap);
        [DllImport("gdi32.dll", EntryPoint="GetObjectW", ExactSpelling=true, SetLastError=true)]
        static extern int GetObject(IntPtr handle, int size, out Bitmap bitmap);
        [DllImport("gdi32.dll")] static extern IntPtr CreateCompatibleDC(IntPtr source);
        [DllImport("gdi32.dll")] static extern bool DeleteDC(IntPtr dc);
        [DllImport("gdi32.dll")] static extern IntPtr CreateBitmap(int w, int h, uint planes, uint depth, IntPtr bits);
        [DllImport("gdi32.dll")] static extern IntPtr SelectObject(IntPtr dc, IntPtr obj);
        [DllImport("user32.dll", SetLastError=true)]
        static extern bool DrawIconEx(IntPtr dc, int x, int y, IntPtr icon,
            int w, int h, uint frame, IntPtr brush, uint flags);

        public static int[] Probe(string path, int frames) {
            IntPtr h = LoadCursorFromFileW(path);
            if (h == IntPtr.Zero) throw new Win32Exception(Marshal.GetLastWin32Error(), path);
            Info info = new Info();
            IntPtr dc = IntPtr.Zero, target = IntPtr.Zero, old = IntPtr.Zero;
            try {
                if (!GetIconInfo(h, out info) || info.Icon != 0 || info.Color == IntPtr.Zero)
                    throw new InvalidOperationException("No color cursor: "+path);
                Bitmap bmp;
                if (GetObject(info.Color, Marshal.SizeOf(typeof(Bitmap)), out bmp) == 0)
                    throw new Win32Exception(Marshal.GetLastWin32Error());
                if (bmp.Width != bmp.Height || info.HotX >= bmp.Width || info.HotY >= bmp.Height)
                    throw new InvalidOperationException("Invalid bounds: "+path);
                dc = CreateCompatibleDC(IntPtr.Zero);
                target = CreateBitmap(bmp.Width, bmp.Height, 1, 32, IntPtr.Zero);
                if (dc == IntPtr.Zero || target == IntPtr.Zero) throw new InvalidOperationException("No bitmap");
                old = SelectObject(dc, target);
                if (old == IntPtr.Zero) throw new InvalidOperationException("No drawing surface");
                for (uint frame=0; frame < frames; ++frame)
                    if (!DrawIconEx(dc, 0, 0, h, bmp.Width, bmp.Height, frame, IntPtr.Zero, 3))
                        throw new InvalidOperationException("Could not draw "+path+" frame "+frame);
                return new int[] { bmp.Width, (int)info.HotX, (int)info.HotY };
            } finally {
                if (old != IntPtr.Zero) SelectObject(dc, old);
                if (target != IntPtr.Zero) DeleteObject(target);
                if (dc != IntPtr.Zero) DeleteDC(dc);
                if (info.Mask != IntPtr.Zero) DeleteObject(info.Mask);
                if (info.Color != IntPtr.Zero) DeleteObject(info.Color);
                DestroyCursor(h);
            }
        }
    }
}
'@
}
$tested = 0
foreach ($state in $catalog.states) {
    foreach ($ext in 'ani', 'cur') {
        $mode = if ($ext -eq 'ani') { 'animated' } else { 'static' }
        $steps = if ($ext -eq 'ani') { $state.frames } else { 1 }
        $name = $state.id + '.' + $ext
        $file = Join-Path (Join-Path $Folder $mode) $name
        $file = (Get-Item -LiteralPath $file).FullName
        $info = [Snowberry.WinCursor]::Probe($file, $steps)
        $size = [string]$info[0]
        if ($catalog.sizes -contains $info[0]) {
            $expected = $state.hotspots.$size
            if ([Math]::Abs($expected[0]-$info[1]) -gt 1 -or [Math]::Abs($expected[1]-$info[2]) -gt 1) {
                throw "Hotspot mismatch in $name. Got $info"
            }
        }
        Write-Host ("{0,-22} {1,3}px  ({2},{3})  {4} frames" -f $name, $size, $info[1], $info[2], $steps)
        $tested++
    }
}
Write-Host "$tested cursor files loaded and drawn without changing any settings."
