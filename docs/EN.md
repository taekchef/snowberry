# Snowberry · Flurry on your desktop

[Try it now](https://taekchef.github.io/snowberry/?follow=1) · [See the two outfits](https://taekchef.github.io/snowberry/#actions) · [Get the source and checksums](https://github.com/taekchef/snowberry/releases/tag/v3.1.0) · [中文说明](../README.md)

Move slowly, flick diagonally, then stop. Hold and drag up to see Flurry kick her feet. Release to let her land. Try one, two, then three quick clicks. Press Esc to leave the browser demo.

## Choose your download

The **companion** follows the pointer and reacts to movement. It runs until you quit and lets clicks pass through. The **theme** plays an animation for each cursor role, such as a link or text selection. Your operating system and apps decide when roles change.

| Desktop | Companion · 桌面跟随 | Theme · 系统指针 |
| --- | --- | --- |
| Windows 10 or 11 | [Portable x64, unsigned](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Companion-Windows.zip) | [ANI and CUR](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Windows.zip) |
| macOS | [Experimental, build on macOS 12+](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Companion-macOS.zip) | [Mousecape](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-macOS.zip) |
| Linux | [X11 with Python 3 and GTK 3](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Companion-Linux.tar.gz) | [Xcursor](https://raw.githubusercontent.com/taekchef/snowberry/downloads/v3.1.0/Snowberry-Linux.tar.gz) |

For a single Flurry, pair the companion with your usual cursor or the strawberry tools in the companion download. A full theme also draws the character inside the cursor. The companion samples mouse movement and button state locally while active. It does not record paths or send them anywhere.

## Run the companion

Extract the whole archive first. Start with the default 64-pixel canvas and 8-pixel gap. Settings use logical units, so high-density displays can use more physical pixels. Try a [smaller daisy sweater](https://taekchef.github.io/snowberry/?follow=1&outfit=daisy&size=48&gap=4&threshold=0.8) in the browser first.

- **Windows** · Open `Snowberry-Companion.exe`. Use the tray icon for settings or quit. The Windows build has been checked under Wine. Physical multi-monitor behavior still needs confirmation on Windows.
- **macOS** · Install Apple’s Xcode Command Line Tools or Xcode. Open `Snowberry.command` to build the app locally. For later runs, open `Snowberry.app`. Look in the menu bar for settings. The motion code has been tested with Swift on Linux. The app still needs testing on a Mac.
- **Linux** · In the extracted directory, run `sh ./Snowberry.sh`. It uses system Python 3 with PyGObject and GTK 3. Keep the settings window open or minimized. Close it to quit. On Wayland, use the cursor theme where your desktop supports Xcursor.

## Apply or remove a theme

- **Windows** · Open `Berry` or `Daisy`, run `Install.cmd` and press Y. Open Mouse Properties with `main.cpl`. In Pointers, select an Animated or Still scheme and apply it. To remove the theme, apply your previous scheme first, then run the matching `Uninstall.cmd`. Windows assigns 17 roles by default. Another 15 files are available for manual use.
- **macOS** · Install a compatible version of [Mousecape](https://github.com/alexzielenski/Mousecape/releases). Choose the folder for your system version. Start with `Animated/Berry-32pt.cape`. Import using ⌘O, select it, then choose Capes → Apply Cape. Restore defaults with ⌘R before removing the cape. Each outfit offers 24 roles, with up to 24 frames per animation. Support varies by app and system version.
- **Linux** · In `Snowberry-Linux`, run `python3 install.py` as your normal user, then select Snowberry-Berry or Snowberry-Daisy in desktop settings. Try 48 px first. Switch back to your previous theme before removing the Snowberry links and folders installed in your user account.

## Pick a pose

[Smell a flower](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=inspect&frame=21&yaw=-58&pitch=2&rate=0.5) · [Watch the little frown](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=unavailable&frame=28&yaw=-40&pitch=10&rate=0.5) · [Slow down a swing](https://taekchef.github.io/snowberry/studio.html?outfit=berry&clip=tug&rate=0.25&yaw=-24&pitch=9)

Drag the 3D model to rotate it. Scrub the timeline to pick a frame. The link icon copies the pose and view. Open the [clay view](https://taekchef.github.io/snowberry/studio.html?outfit=daisy&clip=inspect&frame=23&yaw=-71&pitch=5&paper=night&clay=1&rate=0.5) and tap “白模” to switch back to color. You can save either view as a transparent PNG. Cursors always export in color.

The web interface is in Chinese. “动作图鉴” is the action gallery, “3D 工坊” is the studio, “跟随设置” opens the controls and “下载” takes you to downloads.

Snowberry is an independent fan project. The [MIT license](../LICENSE) covers the code and the original strawberry tool icons. Flurry, Animal Crossing and related character rights belong to Nintendo and their respective owners. See the [art notice](../art/NOTICE.txt).
