"""Student management (ADMIN ONLY): list, add and edit students."""
import tkinter as tk
from tkinter import messagebox
from settings import COLOR_BACKGROUND, COLOR_MUTED
from database import db
from helpers import hash_password, get_all_students, get_section_options, get_section_of, NO_SECTION


class StudentManagementPages:
    def students_page(self):
        if not self.require_role("admin"):
            return
        self.add_title("Student Management")
        button_row = tk.Frame(self.content, bg=COLOR_BACKGROUND)
        button_row.pack(fill="x", pady=(0, 8))

        card = self.add_card(fill="both", expand=True)
        rows = [(s["username"], (s["name"], s["username"], s["email"], s["section"] or "-",
                                 "%.2f" % db.hours.get(s["username"], 0)))
                for s in get_all_students()]
        table = self.add_table(card, [("Name", 200), ("Username", 130), ("Email", 220), ("Section", 100), ("Hours", 80)],
                               rows, empty_text="No students registered.", height=14)

        def edit_selected():
            if table is None or not table.selection():
                return messagebox.showinfo("Students", "Please select a student first.")
            self.show_page(self.student_form_page, table.selection()[0])

        self.add_button(button_row, "+ Add New Student",
                        lambda: self.show_page(self.student_form_page, None), side="left")
        self.add_button(button_row, "Edit Selected", edit_selected, color=COLOR_MUTED, side="left")

    def student_form_page(self, username, default_section=""):
        """Add a new student (username=None) or edit an existing one.
        default_section pre-fills the Section box for a new student."""
        if not self.require_role("admin"):
            return
        student = db.users.get(username) if username else None
        self.add_title(("Edit" if student else "Add") + " Student")
        card = self.add_card()
        name_entry = self.add_entry(card, "Full Name", student["name"] if student else "")
        email_entry = self.add_entry(card, "Email", student["email"] if student else "")
        # Sections are chosen from the list the admin manages on the Sections page
        section_value = get_section_of(student) if student else default_section
        section_value = "" if section_value == NO_SECTION else section_value
        section_entry = self.add_dropdown(card, "Section (add new ones on the Sections page)",
                                          get_section_options(), section_value)
        username_entry = self.add_entry(card, "Username", student["username"] if student else "",
                                        state="disabled" if student else "normal")      # cannot change username
        password_label = "Password (leave blank to keep current)" if student else "Password"
        password_entry = self.add_entry(card, password_label, show="*")

        def save():
            missing_basics = not (name_entry.get().strip() and email_entry.get().strip())
            missing_new_account = not student and not (username_entry.get().strip() and password_entry.get())
            if missing_basics or missing_new_account:
                return messagebox.showerror("Student", "Please fill in all required fields.")
            if student:
                student.update({"name": name_entry.get().strip(), "email": email_entry.get().strip(),
                                "section": section_entry.get().strip()})
                if password_entry.get():
                    student["password"] = hash_password(password_entry.get())
            else:
                new_username = username_entry.get().strip().lower()
                if new_username in db.users or new_username in db.admins:
                    return messagebox.showerror("Student", "Student already exists.")
                db.users[new_username] = self.build_account("student", name_entry.get(), email_entry.get(),
                                                            section_entry.get(), new_username, password_entry.get())
            db.save()
            messagebox.showinfo("Student", "Student saved.")
            self.show_page(self.students_page)

        self.add_button(card, "Save", save, pady=(12, 0))
        self.add_button(card, "Cancel", lambda: self.show_page(self.students_page), color=COLOR_MUTED, pady=(6, 0))
