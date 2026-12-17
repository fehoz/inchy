"""inchy - a borderless, always-on-top on-screen ruler in pixels, centimetres or inches."""
import json
import os
import tkinter as tk

UNITS = ("px", "cm", "in")
THICK = 70
GRIP = 14


def config_dir(name="inchy"):
    base = os.environ.get("APPDATA") if os.name == "nt" else os.path.expanduser("~/.config")
    path = os.path.join(base or os.path.expanduser("~"), name)
    os.makedirs(path, exist_ok=True)
    return path


def tick_plan(length_px, unit, px_per_unit):
    """Yield (position_px, label_or_None, tick_length_fraction) for a ruler."""
    if unit == "px":
        minor, mid, major = 10, 50, 100
        step_px = 1.0
    elif unit == "cm":
        minor, mid, major = 1, 5, 10      # in millimetres
        step_px = px_per_unit / 10.0
    else:
        minor, mid, major = 1, 4, 8       # in eighths of an inch
        step_px = px_per_unit / 8.0
    ticks = []
    i = 0
    while i * step_px <= length_px:
        if i % major == 0:
            label = str(i if unit == "px" else i // major)
            ticks.append((i * step_px, label, 0.8))
        elif i % mid == 0:
            ticks.append((i * step_px, None, 0.55))
        elif i % minor == 0:
            ticks.append((i * step_px, None, 0.3))
        i += 1
    return ticks


def to_unit(px, unit, px_per_unit):
    return px if unit == "px" else px / px_per_unit


class Inchy:
    def __init__(self, root):
        self.root = root
        self.unit = "px"
        self.vertical = False
        self.length = 800
        self.alpha = 0.9
        self.mouse = None
        root.title("inchy")
        root.overrideredirect(True)
        try:
            root.attributes("-topmost", True)
        except tk.TclError:
            pass
        self.canvas = tk.Canvas(root, bg="#fff8d6", highlightthickness=1,
                                highlightbackground="#222222")
        self.canvas.pack(fill="both", expand=True)
        self.px_cm = root.winfo_fpixels("1c")
        self.px_in = root.winfo_fpixels("1i")
        self.apply_geometry(60, 120)
        self.set_alpha(self.alpha)
        c = self.canvas
        c.bind("<Configure>", lambda e: self.redraw())
        c.bind("<ButtonPress-1>", self.press)
        c.bind("<B1-Motion>", self.drag)
        c.bind("<Motion>", self.hover)
        for key, fn in (("h", self.toggle_orientation), ("u", self.cycle_unit),
                        ("plus", lambda: self.set_alpha(self.alpha + 0.1)),
                        ("minus", lambda: self.set_alpha(self.alpha - 0.1)),
                        ("Escape", root.destroy)):
            root.bind("<%s>" % key, lambda e, f=fn: f())
        for key, dx, dy in (("Left", -1, 0), ("Right", 1, 0), ("Up", 0, -1), ("Down", 0, 1)):
            root.bind("<%s>" % key, lambda e, dx=dx, dy=dy: self.nudge(dx, dy))
        root.focus_force()
        self.redraw()

    def apply_geometry(self, x, y):
        w, h = (THICK, self.length) if self.vertical else (self.length, THICK)
        self.root.geometry("%dx%d+%d+%d" % (w, h, x, y))

    def ppu(self):
        return {"px": 1.0, "cm": self.px_cm, "in": self.px_in}[self.unit]

    def set_alpha(self, value):
        self.alpha = min(1.0, max(0.2, value))
        try:
            self.root.attributes("-alpha", self.alpha)
        except tk.TclError:
            pass  # opacity is not supported on every platform

    def toggle_orientation(self):
        self.vertical = not self.vertical
        self.length = self.root.winfo_width() if self.vertical else self.root.winfo_height()
        self.apply_geometry(self.root.winfo_x(), self.root.winfo_y())

    def cycle_unit(self):
        self.unit = UNITS[(UNITS.index(self.unit) + 1) % len(UNITS)]
        self.redraw()

    def nudge(self, dx, dy):
        self.root.geometry("+%d+%d" % (self.root.winfo_x() + dx, self.root.winfo_y() + dy))

    def axis_length(self):
        return self.canvas.winfo_height() if self.vertical else self.canvas.winfo_width()

    def redraw(self):
        c = self.canvas
        c.delete("all")
        thick = c.winfo_width() if self.vertical else c.winfo_height()
        for pos, label, frac in tick_plan(self.axis_length(), self.unit, self.ppu()):
            size = thick * frac
            if self.vertical:
                c.create_line(0, pos, size, pos)
                if label:
                    c.create_text(size + 3, pos + 2, text=label, anchor="nw", font=("TkDefaultFont", 8))
            else:
                c.create_line(pos, 0, pos, size)
                if label:
                    c.create_text(pos + 3, size, text=label, anchor="nw", font=("TkDefaultFont", 8))
        self.readout = c.create_text(thick / 2 if self.vertical else 8,
                                     thick - 14 if not self.vertical else 10,
                                     anchor="w" if not self.vertical else "n", text=self.status(),
                                     fill="#a00000", font=("TkDefaultFont", 9, "bold"))
        c.create_rectangle(c.winfo_width() - GRIP, c.winfo_height() - GRIP,
                           c.winfo_width(), c.winfo_height(), fill="#888888")

    def status(self):
        if self.mouse is None:
            return self.unit
        pos = self.mouse[1] if self.vertical else self.mouse[0]
        value = to_unit(pos, self.unit, self.ppu())
        return "%.2f %s  (screen %d, %d)" % (value, self.unit, self.root.winfo_pointerx(),
                                           self.root.winfo_pointery())

    def hover(self, event):
        self.mouse = (event.x, event.y)
        self.canvas.itemconfigure(self.readout, text=self.status())

    def press(self, event):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.resizing = event.x > w - GRIP and event.y > h - GRIP
        self.origin = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def drag(self, event):
        if self.resizing:
            w = max(120, event.x_root - self.root.winfo_x())
            h = max(120, event.y_root - self.root.winfo_y())
            self.length = h if self.vertical else w
            self.apply_geometry(self.root.winfo_x(), self.root.winfo_y())
        else:
            self.root.geometry("+%d+%d" % (event.x_root - self.origin[0], event.y_root - self.origin[1]))


def main():
    root = tk.Tk()
    Inchy(root)
    root.mainloop()


if __name__ == "__main__":
    main()
