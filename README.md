# inchy
Run inchy and a thin, borderless ruler floats above your other windows, ready to measure whatever is on your display.

## Use

```
python3 app.py
```

Or download `inchy.pyz` from the Releases page and run `python3 inchy.pyz`.

Needs Python 3.8+ with Tk (`sudo apt install python3-tk` on Debian/Ubuntu).

Drag the ruler by its body. Drag the grey square in the bottom-right corner to resize. Move the pointer along it and the red text shows the position in the current unit, plus the pointer's screen coordinates.

## Controls

| Key | Does |
| --- | --- |
| H | Flip between horizontal and vertical |
| U | Cycle units: px, cm, in |
| + | More opaque |
| - | More transparent |
| Arrow keys | Nudge the window one pixel |
| Esc | Quit |

There is no title bar and no close button, so Esc is the way out. If the window does not react to keys, click it once to give it focus.

## Units

All three units come from Tk, which asks the operating system how many pixels fit in a centimetre and an inch (`winfo_fpixels`). Those figures are only as good as the display information your system reports.

- **px** labels every 100 pixels with ticks every 10, and longer ticks at 50.
- **cm** has a tick per millimetre, a taller one at 5 mm and a numbered one every centimetre.
- **in** divides each inch into eighths, with a taller mark at the half inch.

## Calibrating

Out of the box a ruler is only as accurate as your operating system's idea of screen density. Hold a physical ruler or a credit card (85.6 mm wide) against the glass and compare. If the numbers are off by a few per cent, that is the display reporting a rounded DPI. On high-density screens where the system scales the interface, Tk may also report logical pixels rather than physical ones, so "px" can mean something different than in a screenshot. inchy has no calibration setting yet.

## Limits

- Always-on-top works through a window hint, and some Linux window managers ignore it for borderless windows.
- Opacity needs a compositor. On platforms without one the + and - keys simply do nothing.
- A borderless window on macOS may not take keyboard focus until clicked, and Mission Control can hide it.
- Moving between monitors with different scaling can change the real size of an inch on screen.
- The ruler measures along a single axis; there is no angle or rectangle tool.

## Platform notes

On Windows and macOS the transparency and topmost hints work reliably, and inchy behaves the same way on both. On Linux it depends on the window manager: GNOME, KDE and Xfce all honour the hint under X11, while some Wayland sessions place Tk windows through XWayland and may ignore requests to stay on top or to be positioned at a given spot. If your session does that, try running under X11, or accept that the ruler will sit with the other windows.

The default size is 800 by 70 pixels and it opens at a fixed position near the top-left corner of the primary display. Because nothing is stored, every launch starts the same way, which is predictable if a little repetitive. Resizing has a floor of 120 pixels so the grip always stays reachable.

The tick colours are a pale yellow background with dark lines and red readout text, chosen to stay visible over both light pages and dark editors. If you want a different palette, the colour strings sit near the top of the canvas setup and the readout call.

## Measuring recipes

To check the width of a button, line the zero tick up with its left edge by nudging the ruler with the arrow keys, then read the number at the right edge. Nudging moves exactly one pixel per key press, which is much steadier than a mouse drag when you need to land on a boundary.

To measure a vertical gap, press H and drag the ruler beside it. The readout follows the pointer along the long axis, so you can also skip the ruler body entirely and simply hover over the point of interest and read the value in the red text.

For print work, switch to cm or in and set your document zoom to 100 per cent first. Zoom levels other than 100 per cent mean the document's inch is not the screen's inch, and the ruler will disagree with the page.

## How it is built

One class owns the window and one pure function computes tick marks from a length, a unit and the pixels per unit. Drawing is a single canvas that is cleared and redrawn whenever the size, unit or orientation changes. Because the tick plan does not touch Tk at all, it is easy to read and easy to change if you want a different layout, such as numbering every half centimetre.

## Storage

None. inchy does not save a position or a unit between runs. The config helper in the source only creates `~/.config/inchy/` (or `%APPDATA%\inchy`) for later use.

## Troubleshooting

**The ruler appears but I cannot find a way to close it.** Press Esc while it has focus. Click it first if needed.

**The ruler vanished behind another window.** Some window managers drop the always-on-top flag when you switch desktops. Restart inchy to put it back on top.

**Labels overlap on the vertical ruler.** Make it longer, or switch to a coarser unit with U.

**The window is tiny on a 4K screen.** The pixel unit counts real pixels, so thickness is fixed at 70. Resize from the corner.

## What might come next

- Remembering the last position, unit and orientation.
- A calibration step using a known length.
- Click to place a marker line, and a readout of the distance between two markers.
- A protractor mode.

## Licence

MIT.
