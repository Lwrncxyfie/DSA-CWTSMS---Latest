"""Dashboard background picture, set by the ADMIN and shown on the STUDENT and INSTRUCTOR dashboards.

HOW IT LOOKS (all numbers and colours are in settings.py, search for "Dashboard background look"):
  1. The picture fills the whole window under the menu bar.
  2. A colour gradient "tint" is laid over the picture.
  3. Cards and number boxes become "glass": see-through panels with their own gradient.
Tkinter widgets cannot be truly transparent, so each panel shows a cut-out of the picture mixed with
the glass colour (the same trick used for "frosted glass" effects). Needs Pillow: pip install pillow

HOW THE ADMIN USES IT:  picture button (top right) > Choose picture... / Remove picture / Preview.
The admin's own dashboard stays plain unless Preview is switched on."""
import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
from settings import (BACKGROUND_FOLDER, MAX_BACKGROUND_MB, GRADIENT_DIRECTION, BACKGROUND_TINT_TOP,
                      BACKGROUND_TINT_BOTTOM, BACKGROUND_TINT_STRENGTH, GLASS_COLOR_TOP, GLASS_COLOR_BOTTOM,
                      GLASS_OPACITY)
from database import db
from helpers import fit_image_to_size, make_gradient

try:                                    # Pillow is needed for this feature
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None

DASHBOARD_PAGES = ("student_dashboard_page", "staff_dashboard_page")


class DashboardBackground:
    # Defaults (each page draw sets them again)
    background_is_showing = False       # True while the current page is drawn on top of the picture
    preview_background = False          # admin only: show the picture on the admin's own dashboard too
    picture_items = []                  # everything that shows part of the picture (see paint_item)
    layers = None                       # {"page": picture + tint, "glass": page + glass colour}
    layer_size = None
    picture_source = None               # the chosen picture, loaded once
    rebuild_job = None

    # ---------- The shared picture ----------
    def get_background_path(self):
        """Full path of the picture the admin chose, or None."""
        name = db.app_settings.get("dashboard_background")
        path = os.path.join(BACKGROUND_FOLDER, name) if name else None
        return path if path and os.path.exists(path) else None

    def should_show_background(self, page):
        """Dashboards of students and instructors always; the admin's only while previewing."""
        if not self.username or page.__name__ not in DASHBOARD_PAGES:
            return False
        return self.role in ("student", "instructor") or self.preview_background

    # ---------- Admin menu (top right) ----------
    def draw_background_menu(self):
        if self.role != "admin":
            return
        color = self.theme_color
        button = tk.Menubutton(self.header, text="\U0001F5BC", bg=color, fg="white", bd=0,
                               activebackground=color, activeforeground="white", cursor="hand2")
        menu = tk.Menu(button, tearoff=0)
        menu.add_command(label="Choose picture for student/instructor dashboards...", command=self.choose_background)
        menu.add_command(label="Remove picture", command=self.remove_background)
        menu.add_separator()
        menu.add_command(label="Stop preview" if self.preview_background else "Preview on my dashboard",
                         command=self.toggle_preview)
        button.configure(menu=menu)
        button.pack(side="right", padx=4)

    def toggle_preview(self):
        self.preview_background = not self.preview_background
        self.go_to_dashboard()

    def choose_background(self):
        if self.role != "admin":
            return
        if Image is None:
            return messagebox.showerror("Background", "This feature needs Pillow.\nRun: pip install pillow")
        path = filedialog.askopenfilename(title="Choose a background picture",
                                          filetypes=[("Pictures", "*.png *.jpg *.jpeg *.gif *.bmp *.webp")])
        if not path:
            return
        if os.path.getsize(path) > MAX_BACKGROUND_MB * 1024 * 1024:
            return messagebox.showerror("Background", f"Please choose a picture smaller than {MAX_BACKGROUND_MB} MB.")
        try:                                                    # make sure it is really a picture
            with Image.open(path) as picture:
                picture.verify()
        except Exception:
            return messagebox.showerror("Background", "That file could not be opened as a picture.")

        # Save a copy so the picture still works if the original file is moved or deleted
        os.makedirs(BACKGROUND_FOLDER, exist_ok=True)
        saved_name = "dashboard_background" + os.path.splitext(path)[1].lower()
        saved_path = os.path.join(BACKGROUND_FOLDER, saved_name)
        if os.path.abspath(path) != os.path.abspath(saved_path):
            shutil.copy(path, saved_path)
        self.delete_old_background(keep=saved_name)
        db.app_settings["dashboard_background"] = saved_name
        db.save()
        self.picture_source = None                              # load the new picture next time
        self.preview_background = True                          # so the admin can see the result
        self.go_to_dashboard()

    def remove_background(self):
        if self.role != "admin":
            return
        if db.app_settings.get("dashboard_background"):
            self.delete_old_background()
            db.app_settings.pop("dashboard_background", None)
            db.save()
            self.picture_source = None
            self.preview_background = False
            self.go_to_dashboard()
        else:
            messagebox.showinfo("Background", "There is no background picture to remove.")

    def delete_old_background(self, keep=None):
        old_name = db.app_settings.get("dashboard_background")
        if old_name and old_name != keep:
            try:
                os.remove(os.path.join(BACKGROUND_FOLDER, old_name))
            except OSError:
                pass

    # ---------- Called by show_page() before every page is drawn ----------
    def apply_dashboard_background(self, page):
        """Sets up the picture for this page (or switches it off). Everything the page draws
        afterwards is drawn on top of it."""
        for old in getattr(self, "stage_pictures", []):
            old.destroy()
        self.stage_pictures = []
        self.picture_items = []
        self.background_is_showing = False
        if Image is None or not self.should_show_background(page):
            return
        path = self.get_background_path()
        if not path:
            return
        if self.picture_source is None:
            self.picture_source = Image.open(path).convert("RGB")
            self.picture_source.thumbnail((2560, 1600))         # huge pictures would make resizing slow
            self.layers = None
        self.background_is_showing = True
        # The picture behind the whole window (margins included) and behind the page area
        self.stage_pictures.append(self.make_picture_label(self.stage, "page"))
        self.make_picture_label(self.content, "page")
        # The page is only laid out a moment later, so repaint once things have settled
        self.after(60, self.repaint_all)
        self.after(250, self.repaint_all)

    # ---------- Building blocks the pages use (see widgets.py) ----------
    def make_picture_label(self, frame, kind, inner_padx=0, inner_pady=0):
        """Fill a frame with a cut-out of the picture. kind="page" = picture + tint, "glass" = see-through panel.
        inner_padx/inner_pady = the frame's own padding, which place() would otherwise leave out."""
        label = tk.Label(frame, bd=0)
        label.place(x=-inner_padx, y=-inner_pady, relwidth=1, relheight=1,
                    width=2 * inner_padx, height=2 * inner_pady)
        label.lower()                                           # behind everything else in the frame
        self.register_picture_item(label, kind, "image")
        return label

    def make_glass_frame(self, parent, kind="glass", **frame_options):
        """A frame that looks like see-through glass (kind="page" = no glass colour, just the picture)."""
        frame = tk.Frame(parent, bd=0, highlightthickness=0, **frame_options)
        self.make_picture_label(frame, kind, frame_options.get("padx", 0), frame_options.get("pady", 0))
        return frame

    def make_see_through(self, widget, kind="glass"):
        """Make a text label blend into the glass behind it: the label shows its own piece of the
        picture, with the text drawn on top."""
        # No border or padding: otherwise the label would grow a little on every repaint
        widget.configure(compound="center", bd=0, padx=0, pady=0, highlightthickness=0)
        self.register_picture_item(widget, kind, "image")

    # ---------- Painting ----------
    def register_picture_item(self, widget, kind, mode):
        self.picture_items.append((widget, kind, mode))
        widget.bind("<Configure>", lambda event: self.paint_item(widget, kind, mode), add="+")

    def build_layers(self, width, height):
        """Make the two full-window images that every panel cuts its piece from."""
        picture = fit_image_to_size(self.picture_source, width, height)
        tint = make_gradient(width, height, BACKGROUND_TINT_TOP, BACKGROUND_TINT_BOTTOM, GRADIENT_DIRECTION)
        page = Image.blend(picture, tint, BACKGROUND_TINT_STRENGTH)
        glass_color = make_gradient(width, height, GLASS_COLOR_TOP, GLASS_COLOR_BOTTOM, GRADIENT_DIRECTION)
        glass = Image.blend(page, glass_color, GLASS_OPACITY)
        self.layers = {"page": page, "glass": glass}
        self.layer_size = (width, height)

    def paint_item(self, widget, kind, mode):
        """Show the right part of the picture on one widget."""
        try:
            width, height = widget.winfo_width(), widget.winfo_height()
            stage_size = (self.stage.winfo_width(), self.stage.winfo_height())
            if width < 2 or height < 2 or stage_size[0] < 2:
                return
            if self.layers is None:
                self.build_layers(*stage_size)
            elif self.layer_size != stage_size and self.rebuild_job is None:
                self.rebuild_job = self.after(120, self.repaint_all)   # window was resized: rebuild soon
            left = widget.winfo_rootx() - self.stage.winfo_rootx()
            top = widget.winfo_rooty() - self.stage.winfo_rooty()
            piece = self.layers[kind].crop((left, top, left + width, top + height))
            photo = ImageTk.PhotoImage(piece)
            widget.configure(image=photo)
            widget.image = photo                                # keep a reference, or Tkinter drops the picture
        except tk.TclError:
            pass                                                # the widget was closed meanwhile

    def repaint_all(self):
        """Rebuild the images if the window size changed, then repaint every panel."""
        self.rebuild_job = None
        if not self.background_is_showing:
            return
        stage_size = (self.stage.winfo_width(), self.stage.winfo_height())
        if stage_size[0] >= 2 and self.layer_size != stage_size:
            self.build_layers(*stage_size)
        self.picture_items = [item for item in self.picture_items if item[0].winfo_exists()]
        for widget, kind, mode in self.picture_items:
            self.paint_item(widget, kind, mode)
