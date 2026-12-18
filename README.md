# OXO 1952 on Linux

Play A. S. Douglas’s archived 1952 noughts-and-crosses program on an emulated
EDSAC. This project is an unofficial installer, launcher and optional
mouse-control adapter. It is not a new game or a new emulator.

The [Computer History Museum](https://www.computerhistory.org/timeline/1952/)
describes the original machine and its telephone dial. Here, the dial and
CRT are drawn by [Warwick’s EdsacLX](https://www.dcs.warwick.ac.uk/~edsac/Software/Software1.html),
which executes the archived OXO paper tape.

## Play on Linux

1. Download EdsacLX_Setup.zip from the Warwick page above. This installer
   recognises the archive tested in December 2026; it refuses unknown bytes
   rather than running a self-extracting script. Nothing from the archive
   is bundled here.
2. Run `python3 install_oxo.py ~/Downloads/EdsacLX_Setup.zip` as your desktop
   user, then run `./launch_oxo.sh`. You need x86-64 Linux, X11 and the
   emulator’s GTK 2 libraries. Python 3.10+ is required for this installer.
3. In the emulator, **File → Open** the tape path printed by the installer.
   Click **Start** and wait for the prompt. Click **1** on the dial to play
   first. Board positions are numbered `9 8 7 / 6 5 4 / 3 2 1`.

## Optional local MCP

Set the stdio command in a local MCP client to `python3`, with the absolute
path to `edsac_mcp.py` as its argument. Run in the same X11 desktop session
with `DISPLAY` and `XAUTHORITY` available. If you used a custom destination,
set `OXO_HOME` to that directory.

The adapter exposes **only** window status, Start and ten numbered clicks.
It refuses root, an unfocused or mismatched process or window, arbitrary
coordinates and arbitrary commands. It is designed for the tested
614×386 EDSAC controls window, not for public or remote desktop access.

Verified on x86-64 Debian Linux: archived tape ran unchanged, and a
five-move playthrough ended with **DRAWN GAME** in the emulator.
The public installer’s extraction is tested independently of the display.
Emulator and tape remain with their respective rights holders.
