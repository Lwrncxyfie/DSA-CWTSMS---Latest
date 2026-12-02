"""Analytics for instructors and admins (instructors can only view; admins can also add/edit students).
Left side: a list of pages ("All Students" and one page per section).
Right side: numbers and the student table for the page you picked."""
import tkinter as tk
from settings import COLOR_BACKGROUND
from database import db
from helpers import get_all_students, get_section_names, get_section_of, get_students_in_section, get_report_counts, NO_SECTION


class AnalyticsPages:
    def analytics_page(self):
        self.add_title("Data Analytics")
        sections = get_section_names()
        layout = tk.Frame(self.content, bg=COLOR_BACKGROUND)
        layout.pack(fill="both", expand=True)

        # Left: list of pages
        menu_card = self.add_card(layout, side="left", fill="y", pady=0)
        self.add_label(menu_card, "Pages", bold=True, size=12)
        page_list = tk.Listbox(menu_card, exportselection=False, width=24, height=16, font=("Segoe UI", 10),
                               activestyle="none", relief="flat", selectbackground=self.theme_color,
                               selectforeground="white")
        page_list.insert("end", f"All Students ({len(get_all_students())})")
        for name in sections:
            page_list.insert("end", f"{name} ({len(get_students_in_section(name))})")
        page_list.pack(fill="y", expand=True)

        # Right: the chosen page
        panel = tk.Frame(layout, bg=COLOR_BACKGROUND)
        panel.pack(side="left", fill="both", expand=True, padx=(10, 0))

        def show_chosen_page(event=None):
            chosen = page_list.curselection()
            index = chosen[0] if chosen else 0
            self.draw_analytics_panel(panel, None if index == 0 else sections[index - 1])

        page_list.bind("<<ListboxSelect>>", show_chosen_page)
        page_list.selection_set(0)
        show_chosen_page()

    def draw_analytics_panel(self, panel, section):
        """Fill the right side. section=None means the general page with ALL students."""
        for widget in panel.winfo_children():
            widget.destroy()
        students = get_all_students() if section is None else get_students_in_section(section)
        counts = get_report_counts(students)
        total_hours = sum(db.hours.get(s["username"], 0.0) for s in students)
        average = total_hours / len(students) if students else 0.0
        submitted = sum(c[0] for c in counts.values())
        approved = sum(c[1] for c in counts.values())

        self.add_label(panel, "All Students" if section is None else f"Section: {section}",
                       bold=True, size=14, bg=COLOR_BACKGROUND)
        first_box = ("Sections", len(get_section_names())) if section is None else ("Approved Reports", approved)
        self.add_stat_boxes([(len(students), "Students"), (first_box[1], first_box[0]),
                             ("%.2f" % total_hours, "Total Hours"), ("%.2f" % average, "Avg Hours/Student"),
                             (submitted, "Reports Submitted")], parent=panel)

        # Buttons
        button_row = tk.Frame(panel, bg=COLOR_BACKGROUND)
        button_row.pack(fill="x", pady=(0, 6))
        is_admin = self.role == "admin"
        if is_admin:
            default_section = "" if section in (None, NO_SECTION) else section
            self.add_button(button_row, "+ Add Student",
                            lambda: self.show_page(self.student_form_page, None, default_section), side="left")

        # Student table (a Section column is only needed on the "All Students" page)
        card = self.add_card(panel, fill="both", expand=True)
        columns = [("Name", 170), ("Username", 110), ("Email", 190)]
        if section is None:
            columns.append(("Section", 100))
        columns += [("Hours", 70), ("Reports", 70), ("Approved", 80)]
        rows = []
        for s in sorted(students, key=lambda s: s["name"].lower()):
            hours = "%.2f" % db.hours.get(s["username"], 0.0)
            section_column = (get_section_of(s),) if section is None else ()
            rows.append((s["username"], (s["name"], s["username"], s["email"]) + section_column
                         + (hours,) + counts[s["username"]]))
        self.add_table(card, columns, rows, empty_text="No students in this section yet.", height=12,
                       on_open=(lambda username: self.show_page(self.student_form_page, username)) if is_admin else None)
        if is_admin:
            self.add_label(card, "Double-click a student to edit.", muted=True, size=8)
