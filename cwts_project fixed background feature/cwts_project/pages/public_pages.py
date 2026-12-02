"""Pages anyone can open (no login needed): home, login, register, admin register."""
import tkinter as tk
from tkinter import messagebox
from settings import COLOR_BACKGROUND, COLOR_MUTED, COLOR_BORDER, ADMIN_CODE, MAX_ADMINS
from database import db
from helpers import hash_password, check_password, get_section_options


class PublicPages:
    def home_page(self):
        box = self.add_card(pady=20, ipady=25)
        tk.Label(box, text="CWTS Activity Reporting & Monitoring System", bg="white",
                 font=("Segoe UI", 20, "bold")).pack()
        tk.Label(box, text="Submit community service reports, track attendance, and keep CWTS records "
                           "organised in one place.", bg="white", fg=COLOR_MUTED).pack(pady=8)

        buttons = tk.Frame(box, bg="white")
        buttons.pack()
        if self.username:
            self.add_button(buttons, "Go to My Dashboard", self.go_to_dashboard, side="left")
        else:
            self.add_button(buttons, "Log In", lambda: self.show_page(self.login_page, False), side="left")
            self.add_button(buttons, "Register (Student/Instructor)",
                            lambda: self.show_page(self.register_page), color=COLOR_MUTED, side="left")

        # Three small info boxes
        info_row = tk.Frame(self.content, bg=COLOR_BACKGROUND)
        info_row.pack(fill="x")
        info_boxes = [
            ("Students", "Time In & Out, activity reports, photo proof, service hour tracking."),
            ("Instructors", "Verify & approve reports, monitor attendance, evaluate student involvement."),
            ("Administrators", "Separate administrative portal, student management, analytics dashboard."),
        ]
        for heading, text in info_boxes:
            box = tk.Frame(info_row, bg="white", highlightbackground=COLOR_BORDER, highlightthickness=1,
                           padx=12, pady=10)
            box.pack(side="left", fill="both", expand=True, padx=5)
            tk.Label(box, text=heading, bg="white", font=("Segoe UI", 12, "bold")).pack(anchor="w")
            tk.Label(box, text=text, bg="white", fg=COLOR_MUTED, wraplength=280, justify="left").pack(anchor="w")

        if not self.username:
            tk.Button(self.content, text="Admin Portal", bg=COLOR_BACKGROUND, fg=COLOR_MUTED, bd=0,
                      cursor="hand2",
                      command=lambda: self.show_page(self.login_page, True, admin=True)).pack(side="bottom", pady=10)

    def login_page(self, is_admin):
        card = self.add_card(pady=40)
        card.pack_configure(fill="none")
        self.add_label(card, "Administrator Login" if is_admin else "Log In", bold=True, size=16)
        username_entry = self.add_entry(card, "Username")
        password_entry = self.add_entry(card, "Password", show="*")

        def log_in(event=None):
            accounts = db.admins if is_admin else db.users
            account = accounts.get(username_entry.get().strip().lower())
            if account and check_password(account["password"], password_entry.get()):
                self.username, self.role = account["username"], account["role"]
                self.go_to_dashboard()
            else:
                message = "Invalid admin credentials." if is_admin else "Invalid username or password."
                messagebox.showerror("Login", message)

        password_entry.bind("<Return>", log_in)         # pressing Enter also logs in
        self.add_button(card, "Log In", log_in, pady=(12, 0))
        if is_admin:
            slots_left = MAX_ADMINS - len(db.admins)
            self.add_label(card, f"No admin account yet? ({slots_left} slots left)", muted=True, pady=(12, 0))
            self.add_button(card, "Register Admin", lambda: self.show_page(self.admin_register_page, admin=True),
                            color=COLOR_MUTED, pady=(4, 0))
            self.add_button(card, "Standard Login", lambda: self.show_page(self.login_page, False),
                            color=COLOR_MUTED, pady=(4, 0))
        else:
            self.add_button(card, "Create an account", lambda: self.show_page(self.register_page),
                            color=COLOR_MUTED, pady=(12, 0))

    def build_account(self, role, name, email, section, username, password):
        """Make the dictionary that describes one user. The password is saved scrambled."""
        return {"username": username, "name": name.strip(), "email": email.strip(),
                "section": section.strip(), "role": role, "password": hash_password(password)}

    def register_page(self):
        card = self.add_card(pady=10)
        card.pack_configure(fill="none")
        self.add_label(card, "Create an Account", bold=True, size=16)
        role_choice = self.add_dropdown(card, "I am a", ["student", "instructor"], "student")
        name_entry = self.add_entry(card, "Full Name")
        email_entry = self.add_entry(card, "Email")
        section_entry = self.add_dropdown(card, "Section (ask your admin if yours is missing)", get_section_options())
        username_entry = self.add_entry(card, "Username")
        password_entry = self.add_entry(card, "Password (min 6 characters)", show="*")
        confirm_entry = self.add_entry(card, "Confirm Password", show="*")

        def register():
            username = username_entry.get().strip().lower()
            password = password_entry.get()
            if not (name_entry.get().strip() and email_entry.get().strip() and username and password):
                messagebox.showerror("Register", "Please fill in all required fields.")
            elif username in db.users or username in db.admins:
                messagebox.showerror("Register", "Username already exists.")
            elif len(password) < 6:
                messagebox.showerror("Register", "Password must be at least 6 characters.")
            elif password != confirm_entry.get():
                messagebox.showerror("Register", "Passwords do not match.")
            else:
                db.users[username] = self.build_account(role_choice.get(), name_entry.get(), email_entry.get(),
                                                        section_entry.get(), username, password)
                db.save()
                messagebox.showinfo("Register", "Registration successful! Please log in.")
                self.show_page(self.login_page, False)

        self.add_button(card, "Register", register, pady=(12, 0))
        self.add_button(card, "Back to Log In", lambda: self.show_page(self.login_page, False),
                        color=COLOR_MUTED, pady=(12, 0))

    def admin_register_page(self):
        slots_left = MAX_ADMINS - len(db.admins)
        card = self.add_card(pady=10)
        card.pack_configure(fill="none")
        self.add_label(card, "Admin Registration", bold=True, size=16)
        self.add_label(card, f"Max {MAX_ADMINS} administrator accounts allowed. {slots_left} slots left.", muted=True)

        if slots_left > 0:
            name_entry = self.add_entry(card, "Full Name")
            email_entry = self.add_entry(card, "Email")
            username_entry = self.add_entry(card, "Username")
            password_entry = self.add_entry(card, "Password (min 8 characters)", show="*")
            confirm_entry = self.add_entry(card, "Confirm Password", show="*")
            code_entry = self.add_entry(card, "Admin Registration Code", show="*")   # the code is in settings.py

            def register_admin():
                username = username_entry.get().strip().lower()
                password = password_entry.get()
                if code_entry.get() != ADMIN_CODE:
                    messagebox.showerror("Admin", "Invalid registration code.")
                elif not (name_entry.get().strip() and email_entry.get().strip() and username):
                    messagebox.showerror("Admin", "Please fill in all required fields.")
                elif username in db.users or username in db.admins:
                    messagebox.showerror("Admin", "Username already exists.")
                elif len(password) < 8 or password != confirm_entry.get():
                    messagebox.showerror("Admin", "Passwords must match and be at least 8 characters.")
                else:
                    db.admins[username] = self.build_account("admin", name_entry.get(), email_entry.get(),
                                                             "", username, password)
                    db.save()
                    messagebox.showinfo("Admin", "Admin registered! Please log in.")
                    self.show_page(self.login_page, True, admin=True)

            self.add_button(card, "Register Admin", register_admin, pady=(12, 0))
        self.add_button(card, "Back to Admin Login", lambda: self.show_page(self.login_page, True, admin=True),
                        color=COLOR_MUTED, pady=(12, 0))
