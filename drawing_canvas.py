import math
import tkinter as tk


class Board(tk.Canvas):
    def __init__(self, parent, points, select, change):
        super().__init__(parent, bg="white", highlightthickness=0, width=540, height=440)
        self.points = points
        self.select = select
        self.change = change
        self.scale = 10
        self.left = -5
        self.bottom = -5
        self.active = None
        self.drag = None
        self.color = "#147568"
        self.bind("<Configure>", self.fit)
        self.bind("<Button-1>", self.click)
        self.bind("<B1-Motion>", self.move)
        self.bind("<ButtonRelease-1>", self.release)

    def fit(self, event=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if self.points:
            xs, ys = zip(*self.points)
            dx = max(1, max(xs) - min(xs))
            dy = max(1, max(ys) - min(ys))
            self.scale = max(1e-12, min((w - 100) / dx, (h - 100) / dy))
            self.left = (min(xs) + max(xs) - w / self.scale) / 2
            self.bottom = (min(ys) + max(ys) - h / self.scale) / 2
        else:
            self.scale = 10
            self.left = self.bottom = -5
        self.draw()

    def pixel(self, x, y):
        return ((x - self.left) * self.scale,
                self.winfo_height() - (y - self.bottom) * self.scale)

    def coords_at(self, event):
        x = self.left + event.x / self.scale
        y = self.bottom + (self.winfo_height() - event.y) / self.scale
        return round(x, 3), round(y, 3)

    def click(self, event):
        self.drag = None
        best = math.inf
        for i, point in enumerate(self.points):
            x, y = self.pixel(*point)
            distance = math.hypot(event.x - x, event.y - y)
            if distance <= 9 and distance < best:
                best = distance
                self.drag = i
        if self.drag is None:
            self.change(None, self.coords_at(event))
        else:
            self.select(self.drag)

    def move(self, event):
        if self.drag is None:
            return
        if 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height():
            self.change(self.drag, self.coords_at(event))

    def release(self, event):
        self.drag = None

    def grid_lines(self):
        w = self.winfo_width()
        h = self.winfo_height()
        step = 10 ** math.floor(math.log10(65 / self.scale))
        if step * self.scale < 32:
            step *= 5
        elif step * self.scale < 60:
            step *= 2

        def ticks(start, size):
            first = math.ceil(start / step)
            last = math.ceil((start + size / self.scale) / step)
            return range(first, last)

        digits = max(0, -math.floor(math.log10(step)))
        width = max(len(f"{x:.{digits}f}") for x in (self.left, self.left + w / self.scale))
        skip = math.ceil((width * 8 + 10) / (step * self.scale))
        for i in ticks(self.left, w):
            x, _ = self.pixel(i * step, self.bottom)
            self.create_line(x, 0, x, h, fill="#dde6ea" if i else "#93a9b4")
            if i % skip == 0:
                label = f"{i * step:.{digits}f}"
                self.create_text(x, h - 12, text=label, fill="#536875")
        for i in ticks(self.bottom, h):
            _, y = self.pixel(self.left, i * step)
            self.create_line(0, y, w, y, fill="#dde6ea" if i else "#93a9b4")
            self.create_text(6, y, anchor="w", text=f"{i * step:.{digits}f}", fill="#536875")

    def draw(self):
        self.delete("all")
        self.grid_lines()
        dots = [self.pixel(*point) for point in self.points]
        if len(dots) > 2:
            fill = "#def3ed" if self.color == "#147568" else "#fce6e3"
            self.create_polygon(dots, fill=fill, outline=self.color, width=2)
        elif len(dots) == 2:
            self.create_line(dots, fill=self.color, width=2)
        for i, (x, y) in enumerate(dots):
            color = "#2063ca" if i == self.active else self.color
            self.create_oval(x-6, y-6, x+6, y+6, fill=color, outline="white")
            self.create_text(x, y-16 if y > 24 else y+16, text=i+1, fill=color,
                             font=("Helvetica", 12, "bold"))
