"""Section management (ADMIN ONLY): add the sections that appear in the drop-down lists."""
from tkinter import messagebox
from settings import COLOR_RED
from database import db
from helpers import get_section_options, get_section_of


class SectionPages:
    def sections_page(self):
        if not self.require_role("admin"):
            return
        self.add_title("Manage Sections")

        # Add a section
        card = self.add_card()
        self.add_label(card, "Sections you add here become choices when people register or when you add a student. "
                             "Each section also gets its own Analytics page.", muted=True)
        name_entry = self.add_entry(card, "New Section Name (example: BSIT 2-1)")

        def add_section():
            name = " ".join(name_entry.get().split())          # remove extra spaces
            if not name:
                return messagebox.showerror("Sections", "Please type a section name.")
            if len(name) > 30:
                return messagebox.showerror("Sections", "Section name is too long (30 characters maximum).")
            if name.lower() in [s.lower() for s in get_section_options()]:
                return messagebox.showerror("Sections", "That section already exists.")
            db.sections.append(name)
            db.sections.sort(key=str.lower)
            db.save()
            self.show_page(self.sections_page)

        name_entry.bind("<Return>", lambda event: add_section())
        self.add_button(card, "+ Add Section", add_section, pady=(10, 0))

        # List of sections
        card = self.add_card(fill="both", expand=True)
        self.add_label(card, "Current Sections", bold=True, size=12)
        rows = [(name, (name, self.count_people_in_section(name, "student"),
                        self.count_people_in_section(name, "instructor")))
                for name in get_section_options()]
        table = self.add_table(card, [("Section", 300), ("Students", 100), ("Instructors", 100)], rows,
                               empty_text="No sections yet. Add one above.", height=10)

        def remove_selected():
            if table is None or not table.selection():
                return messagebox.showinfo("Sections", "Please select a section first.")
            name = table.selection()[0]
            if self.count_people_in_section(name) > 0:
                return messagebox.showerror("Sections", "This section still has students or instructors.\n"
                                                        "Move them to another section first.")
            if messagebox.askyesno("Sections", f"Remove the section '{name}'?"):
                db.sections[:] = [s for s in db.sections if s.lower() != name.lower()]
                db.save()
                self.show_page(self.sections_page)

        if table is not None:
            self.add_button(card, "Remove Selected", remove_selected, color=COLOR_RED, pady=(8, 0))

    def count_people_in_section(self, section_name, role=None):
        """How many people belong to a section. role="student" / "instructor", or None for everyone."""
        return len([u for u in db.users.values()
                    if get_section_of(u).lower() == section_name.lower() and (role is None or u["role"] == role)])
