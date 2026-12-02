"""Reusable building blocks for screens (card, label, button, entry, table...).
Every page uses these, so the look stays the same everywhere.
Names start with "add_" when they put something on the screen."""
import tkinter as tk
from tkinter import ttk
from settings import COLOR_BACKGROUND, COLOR_MUTED, COLOR_BORDER, STATUS_COLORS


class Widgets:
    def add_title(self, text):
        """Big title at the top of a page."""
        if self.background_is_showing:                  # a small glass panel keeps the title readable
            chip = self.make_glass_frame(self.content, padx=14, pady=4)
            chip.pack(anchor="w", pady=(0, 10))
            title = tk.Label(chip, text=text, bg="white", font=("Segoe UI", 18, "bold"), fg="#222")
            title.pack()
            self.make_see_through(title)
            return
        tk.Label(self.content, text=text, bg=COLOR_BACKGROUND, font=("Segoe UI", 18, "bold"),
                 fg="#222").pack(anchor="w", pady=(0, 10))

    def add_card(self, parent=None, **pack_options):
        """A white box with a thin border. Put other widgets inside it."""
        if self.background_is_showing:                  # see-through glass card; it does not stretch down,
            card = self.make_glass_frame(parent or self.content, padx=15, pady=12)   # so the picture stays visible
            card.pack(**({"fill": "x", "pady": 6} | {**pack_options, "fill": "x", "expand": False}))
            return card
        card = tk.Frame(parent or self.content, bg="white", highlightbackground=COLOR_BORDER,
                        highlightthickness=1, padx=15, pady=12)
        card.pack(**({"fill": "x", "pady": 6} | pack_options))
        return card

    def add_label(self, parent, text, bold=False, muted=False, size=10, bg=None, **pack_options):
        """Text. muted=True makes it a small hint colour."""
        weight = "bold" if bold else "normal"
        label = tk.Label(parent, text=text, bg=bg or "white", font=("Segoe UI", size, weight),
                         fg=COLOR_MUTED if muted else "#333",
                         justify="left", anchor="w", wraplength=950)
        label.pack(**({"anchor": "w"} | pack_options))
        if bg is None and self.background_is_showing:
            self.make_see_through(label)                # blend into the glass behind it
        return label

    def add_button(self, parent, text, command, color=None, **pack_options):
        """A coloured button. Use side="left" to put buttons next to each other."""
        color = color or self.theme_color
        button = tk.Button(parent, text=text, command=command, bg=color, fg="white", bd=0,
                           padx=14, pady=5, activebackground=color, activeforeground="white",
                           cursor="hand2", font=("Segoe UI", 10))
        options = {"side": "top", "anchor": "w"} | pack_options     # default: stacked
        if options["side"] == "left":
            options.setdefault("padx", (0, 8))
        button.pack(**options)
        return button

    def add_entry(self, parent, text, value="", show="", state="normal"):
        """A label and a one-line text box. show="*" hides what is typed (passwords)."""
        self.add_label(parent, text, bold=True, size=9, pady=(8, 0))
        entry = tk.Entry(parent, show=show, relief="solid", bd=1, font=("Segoe UI", 10))
        entry.insert(0, value)
        entry.configure(state=state)
        entry.pack(fill="x", ipady=3)
        return entry

    def add_textbox(self, parent, text, value="", height=4):
        """A label and a many-line text box."""
        self.add_label(parent, text, bold=True, size=9, pady=(8, 0))
        textbox = tk.Text(parent, height=height, relief="solid", bd=1, font=("Segoe UI", 10))
        textbox.insert("1.0", value)
        textbox.pack(fill="x")
        return textbox

    def add_dropdown(self, parent, text, choices, value="", editable=False):
        """A label and a drop-down list.
        By default the user can only pick from the choices. editable=True also lets them type a new one."""
        self.add_label(parent, text, bold=True, size=9, pady=(8, 0))
        dropdown = ttk.Combobox(parent, values=choices, state="normal" if editable else "readonly",
                                font=("Segoe UI", 10))
        dropdown.set(value)
        dropdown.pack(fill="x", ipady=2)
        return dropdown

    def add_stat_boxes(self, items, parent=None):
        """A row of number boxes. items = [(number, caption), ...]"""
        glass = self.background_is_showing
        if glass:
            row = self.make_glass_frame(parent or self.content, kind="page")     # just the picture, no seams
        else:
            row = tk.Frame(parent or self.content, bg=COLOR_BACKGROUND)
        row.pack(fill="x", pady=(0, 8))
        for number, caption in items:
            if glass:
                box = self.make_glass_frame(row, padx=10, pady=12)
            else:
                box = tk.Frame(row, bg="white", highlightbackground=COLOR_BORDER, highlightthickness=1,
                               padx=10, pady=12)
            box.pack(side="left", fill="x", expand=True, padx=5)
            number_label = tk.Label(box, text=str(number), bg="white", fg=self.theme_color,
                                    font=("Segoe UI", 20, "bold"))
            caption_label = tk.Label(box, text=caption, bg="white", fg=COLOR_MUTED)
            number_label.pack()
            caption_label.pack()
            if glass:
                self.make_see_through(number_label)
                self.make_see_through(caption_label)

    def add_table(self, parent, columns, rows, on_open=None, empty_text="No data.", height=8):
        """Show a table.
        columns = [(column name, width), ...]
        rows    = [(row id, (value, value, ...)), ...]
        on_open = function called with the row id when the user double-clicks a row.
        Returns the table, or None when there are no rows."""
        if not rows:
            self.add_label(parent, empty_text, muted=True)
            return None
        column_ids = [f"c{i}" for i in range(len(columns))]
        table = ttk.Treeview(parent, columns=column_ids, show="headings", height=height)
        for column_id, (name, width) in zip(column_ids, columns):
            table.heading(column_id, text=name)
            table.column(column_id, width=width, anchor="w")
        for row_id, values in rows:
            table.insert("", "end", iid=str(row_id), values=values)
        if on_open:
            table.bind("<Double-1>", lambda event: table.selection() and on_open(table.selection()[0]))
        table.pack(fill="both", expand=True)
        return table

    def make_status_badge(self, parent, status):
        """A small coloured tag such as Approved / Pending / Rejected."""
        background, text_color = STATUS_COLORS.get(status, ("#dbeafe", "#1e40af"))
        return tk.Label(parent, text=f" {status} ", bg=background, fg=text_color,
                        font=("Segoe UI", 9, "bold"))
