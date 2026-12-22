import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import geometry
import storage
from drawing_canvas import Board


def main():
    root = tk.Tk()
    root.title("Land Survey Area Calculator")
    root.geometry("1040x660")
    root.minsize(880, 540)
    points = []
    saved = []
    files = [("Survey files", "*.json")]

    def select(i, fit=False):
        board.active = i
        if i is not None:
            table.selection_set(str(i))
            table.see(str(i))
        for entry, num in zip(entries, points[i] if i is not None else ("", "")):
            entry.delete(0, "end")
            entry.insert(0, num)
        state = "disabled" if i is None else "normal"
        update.config(state=state)
        remove_btn.config(state=state)
        if fit:
            board.fit()
        else:
            board.draw()

    def pick(event):
        rows = table.selection()
        if rows and int(rows[0]) != board.active:
            select(int(rows[0]))

    def show(i=None, fit=False):
        area, perimeter, lengths, error = geometry.calculate(points)
        bad = bool(error) and (len(points) >= 3 or len(set(points)) < len(points))
        board.color = "#b43830" if bad else "#147568"
        status.config(text=error or "Boundary closed", foreground=board.color)
        area_text.config(text="—" if area is None else f"{area:,.3f} m²")
        perimeter_text.config(text="—" if perimeter is None else f"{perimeter:,.3f} m")
        table.delete(*table.get_children())
        for j, (x, y) in enumerate(points):
            length = f"{lengths[j]:.3f}" if j < len(lengths) else "—"
            row = (j + 1, str(x), str(y), length)
            table.insert("", "end", iid=str(j), values=row)
        select(i, fit)

    def change(i, point, fit=False):
        try:
            point = storage.check(*point)
        except ValueError:
            if board.drag is None:
                messagebox.showerror("Coordinates", "Enter X and Y between -1e12 and 1e12.")
            return
        if i is None:
            i = len(points)
            points.append(point)
        else:
            points[i] = point
        show(i, fit)

    def enter(i=None):
        try:
            point = tuple(float(entry.get()) for entry in entries)
        except ValueError:
            messagebox.showerror("Coordinates", "Enter X and Y between -1e12 and 1e12.")
            return
        change(i, point, fit=True)

    def remove():
        points.pop(board.active)
        board.drag = None
        show(fit=True)

    def discard():
        return points == saved or messagebox.askyesno("Unsaved survey", "Discard changes?")

    def replace(rows):
        points[:] = rows
        saved[:] = rows
        board.drag = None
        show(fit=True)

    def clear():
        if discard():
            replace([])

    def load():
        path = filedialog.askopenfilename(filetypes=files)
        if path and discard():
            try:
                rows = storage.load(path)
            except (OSError, ValueError, RecursionError) as error:
                messagebox.showerror("Cannot open survey", str(error))
                return
            replace(rows)

    def save():
        path = filedialog.asksaveasfilename(filetypes=files, defaultextension=".json")
        if path:
            try:
                storage.save(path, points)
                saved[:] = points
            except OSError as error:
                messagebox.showerror("Cannot save survey", str(error))

    def close():
        if discard():
            root.destroy()

    bar = ttk.Frame(root, padding=12)
    bar.pack(fill="x")
    title = ("Helvetica", 18, "bold")
    ttk.Label(bar, text="Land Survey Area Calculator", font=title).pack(side="left")
    for text, action in [("Save", save), ("Open", load), ("New", clear)]:
        ttk.Button(bar, text=text, command=action).pack(side="right")

    side = ttk.Frame(root, padding=(12, 0, 12, 12))
    side.pack(side="right", fill="y")
    board = Board(root, points, select, change)
    footer = ttk.Frame(root, padding=10)
    footer.pack(side="bottom", fill="x")
    ttk.Label(footer, text="Click to add a point. Drag a point to move it.").pack(side="left")
    ttk.Button(footer, text="Fit view", command=board.fit).pack(side="right")
    board.pack(fill="both", expand=True, padx=(12, 0))

    ttk.Label(side, text="Area").pack(anchor="w")
    area_text = ttk.Label(side, font=title)
    area_text.pack(anchor="w")
    ttk.Label(side, text="Perimeter").pack(anchor="w", pady=(8, 0))
    perimeter_text = ttk.Label(side, font=title)
    perimeter_text.pack(anchor="w")
    status = ttk.Label(side)
    status.pack(anchor="w", pady=10)

    form = ttk.Frame(side)
    form.pack(fill="x")
    entries = []
    for label in ("X (m)", "Y (m)"):
        ttk.Label(form, text=label).pack(side="left")
        entry = ttk.Entry(form, width=12)
        entry.pack(side="left", expand=True, fill="x", padx=5)
        entries.append(entry)

    buttons = ttk.Frame(side)
    buttons.pack(fill="x", pady=8)
    update = ttk.Button(buttons, text="Update", command=lambda: enter(board.active))
    remove_btn = ttk.Button(buttons, text="Remove", command=remove)
    for button in (ttk.Button(buttons, text="Add", command=enter), update, remove_btn):
        button.pack(side="left", expand=True, fill="x")

    ttk.Label(side, text="Length runs from each point to the next.").pack(anchor="w", pady=5)
    cols = ("Point", "X (m)", "Y (m)", "Length (m)")
    table = ttk.Treeview(side, columns=cols, show="headings", selectmode="browse")
    for col, width in zip(cols, (52, 100, 100, 100)):
        table.heading(col, text=col)
        table.column(col, width=width, anchor="center")
    scroll = ttk.Scrollbar(side, command=table.yview)
    scroll.pack(side="right", fill="y")
    table.config(yscrollcommand=scroll.set)
    table.pack(fill="both", expand=True)
    table.bind("<<TreeviewSelect>>", pick)
    root.protocol("WM_DELETE_WINDOW", close)
    show()
    root.mainloop()


if __name__ == "__main__":
    main()
