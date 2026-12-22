# Snowberry 3.7 · Strawberry cursors and desktop companion

[中文](../README.md) · [Try it online](https://taekchef.github.io/snowberry/?follow=1) · [Download](https://github.com/taekchef/snowberry/releases/tag/v3.7.0) · [Motion index](ACTIONS.md) · [Using your own art](ENGINE.md)

Move slowly to take a walk. Sweep the pointer up, down or diagonally to change pose. Drag far enough to lift Flurry off the ground. Let go and watch her land.

Version 3.7 updates the head, cheeks and muzzle on all five outfits. The website and the Mac app can render movement in real time, with frame animation as a fallback. Windows and Linux use the new frame animation.

## Meet Flurry

[Pick a reaction](https://taekchef.github.io/snowberry/play.html) · [Try a gesture](https://taekchef.github.io/snowberry/moves.html) · [Explore all 64 clips](https://taekchef.github.io/snowberry/#actions) · [Open the 3D workshop](https://taekchef.github.io/snowberry/studio.html)

Open the [offline player](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Play.html) in a recent browser for five outfits and the 16 newest reactions. Use the rotation button to inspect her profile. Browsers without WebGL 2 or gzip decompression show a still for each reaction. For the full offline site, follow the [release instructions](https://github.com/taekchef/snowberry/releases/tag/v3.7.0). Extract the archive completely, then open `index.html` for mouse following or `studio.html` for the 3D workshop.

The desktop files are separate from the offline website. Each platform has one package with a strawberry pointer and a companion. Confirm the source and [checksum](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/SHA256SUMS.txt) before opening an unsigned package. Restore your previous system cursor first if your current theme already includes a character.

| Platform | Start | Restore |
| --- | --- | --- |
| [Windows 10 or 11 x64](guide-Windows.png) | Extract [`Snowberry-Companion-Windows.zip`](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Companion-Windows.zip). Open `Snowberry-Companion/Snowberry.exe`. No admin rights required. | Choose 退出雪美 from the tray menu. If needed, run `main.cpl` and reapply your previous scheme under Pointers. |
| [macOS 12+ experimental](guide-macOS.png) | Extract [`Snowberry-Companion-macOS.zip`](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Companion-macOS.zip). Open `Snowberry.command`, type Y and press Return. Install Apple Command Line Tools if prompted, then repeat. Open `Snowberry.app` on subsequent launches. | For the optional pointer, install [Mousecape](https://github.com/alexzielenski/Mousecape/releases), use the companion menu to import the Strawberry cape, then choose Capes → Apply Cape. Press ⌘R in Mousecape to restore defaults before quitting the companion. |
| [Linux](guide-Linux.png) | Extract [`Snowberry-Companion-Linux.tar.gz`](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Companion-Linux.tar.gz). Open a terminal in the folder containing `Snowberry.sh` and run `sh ./Snowberry.sh`. Requires Python 3, GTK 3 and PyGObject. Keep the terminal open. | On X11, choose 退出. On Wayland, install a cursor theme from the wardrobe and select or restore the theme in your desktop settings. Global following and gestures require X11. |

To upgrade, quit the previous companion and extract the new package into its own folder. On Mac, run the new `Snowberry.command`. You can keep an active strawberry-only Mousecape theme.

The Mac application builds locally. It has not been verified on a physical Mac. Windows and macOS packages are unsigned. Do not disable system protections to run an untrusted download.

## Four gestures

With the companion active, release every mouse button and move the pointer in one continuous stroke. Stop briefly after drawing. Wait four seconds after a successful gesture before trying another.

| Movement | Result |
| --- | --- |
| Shake twice, horizontally or vertically | Shivering |
| Heart outline | Blown kiss |
| Circle in either direction | Starry eyes |
| Uppercase Z, starting at the top left | Yawn |

See the [gesture card](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.7.0/Snowberry-Moves.html) for animated directions. Tap a reaction in the player to replay it directly. Tracking and gesture recognition are local. The companion keeps only transient relative movement for the current gesture. You can turn gestures off. The default character size is 64 logical units with an 8-unit gap. Try a smaller size or a larger gap if you work with dense text.

## Source

The [build instructions](VERIFY.md) cover Python 3.12, Blender 4.3.2, the browser tests and platform exporters. Each of the five outfits has 32 pointer clips, 16 movement clips and 16 expressions, totaling 2,536 frames per outfit at 20 fps. The standalone tool kit uses a strawberry example and does not include Flurry.

Snowberry is an unofficial fan project with no affiliation with Nintendo. The [MIT license](../LICENSE) applies only to this project's source code. Fan artwork is for non-commercial use only. See the [third-party IP notice](../art/NOTICE.txt).
