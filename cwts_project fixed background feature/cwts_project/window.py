"""The main window: sets up the app, switches pages (show_page), draws the top menu, logs out.
The pages themselves live in the pages/ folder."""
import tkinter as tk
from tkinter import ttk
from settings import COLOR_BACKGROUND, COLOR_BLUE, COLOR_NAVY
from database import db
from helpers import get_person_name
from widgets import Widgets
from pages.public_pages import PublicPages
from pages.student_pages import StudentPages
from pages.staff_pages import StaffPages
from pages.student_management_pages import StudentManagementPages
from pages.analytics_pages import AnalyticsPages
from pages.section_pages import SectionPages
from dashboard_background import DashboardBackground
from pages.shared_pages import SharedPages


class App(PublicPages, StudentPages, StaffPages, StudentManagementPages, SectionPages, AnalyticsPages, SharedPages, DashboardBackground, Widgets, tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CWTS Management System")
        self.geometry("1280x720")
        self.minsize(1150, 600)
        self.configure(bg=COLOR_BACKGROUND)

        self.username = None            # who is logged in (None = nobody)
        self.role = None                # "student", "instructor" or "admin"
        self.in_admin_portal = False    # True on the admin login / register screens

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", rowheight=26, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#f8fafc")

        self.header = tk.Frame(self)                 # top bar with the menu
        self.header.pack(fill="x")
        self.stage = tk.Frame(self, bg=COLOR_BACKGROUND)     # fills the whole window under the menu bar
        self.stage.pack(fill="both", expand=True)
        self.content = tk.Frame(self.stage, bg=COLOR_BACKGROUND)   # the page goes here (with a margin around it)
        self.content.pack(fill="both", expand=True, padx=25, pady=15)
        self.show_page(self.home_page)

    # ---------- Switching pages ----------
    @property
    def theme_color(self):
        """Navy for admin screens, blue for everyone else."""
        return COLOR_NAVY if self.role == "admin" or self.in_admin_portal else COLOR_BLUE

    def show_page(self, page, *args, admin=False):
        """Go to another page: clear the screen, redraw the top menu, then draw the new page.
        Example: self.show_page(self.report_detail_page, 5)"""
        self.in_admin_portal = admin
        for widget in self.content.winfo_children():
            widget.destroy()
        self.draw_header()
        self.apply_dashboard_background(page)
        page(*args)

    def require_role(self, *allowed_roles):
        """Use at the top of a restricted page:  if not self.require_role("admin"): return
        Shows a message and returns False when the logged-in user is not allowed."""
        if self.role in allowed_roles:
            return True
        self.add_title("Access Denied")
        self.add_label(self.add_card(), "You do not have permission to open this page.", muted=True)
        return False

    def go_to_dashboard(self):
        page = self.student_dashboard_page if self.role == "student" else self.staff_dashboard_page
        self.show_page(page)

    # ---------- Top menu ----------
    def get_menu_items(self):
        """The menu buttons for the logged-in role: [(button text, page method), ...]"""
        menus = {
            "student": [("Dashboard", self.student_dashboard_page),
                        ("Time In/Out", self.student_attendance_page),
                        ("My Reports", self.student_reports_page),
                        ("Submit Report", self.report_form_page)],
            "instructor": [("Dashboard", self.staff_dashboard_page),
                           ("Reports", self.staff_reports_page),
                           ("Attendance", self.staff_attendance_page),
                           ("Evaluations", self.evaluations_page),
                           ("Activities", self.staff_activities_page),
                           ("Analytics", self.analytics_page)],
            "admin": [("Dashboard", self.staff_dashboard_page),
                      ("Students", self.students_page),
                      ("Sections", self.sections_page),
                      ("Activities", self.staff_activities_page),
                      ("Reports", self.staff_reports_page),
                      ("Attendance", self.staff_attendance_page),
                      ("Analytics", self.analytics_page)],
        }
        everyone = [("Announcements", self.announcements_page), ("Feedback", self.feedback_page)]
        return menus[self.role] + everyone

    def draw_header(self):
        for widget in self.header.winfo_children():
            widget.destroy()
        color = self.theme_color
        self.header.configure(bg=color)

        # Title button (goes to the home page)
        title = "CWTS  " + ("Admin Portal" if color == COLOR_NAVY else "Management System")
        tk.Button(self.header, text=title, command=lambda: self.show_page(self.home_page),
                  bg=color, fg="white", bd=0, activebackground=color, activeforeground="white",
                  font=("Segoe UI", 11, "bold"), cursor="hand2").pack(side="left", padx=15, pady=10)
        if not self.username:
            return          # nobody logged in: show only the title

        # Menu buttons
        for text, page in self.get_menu_items():
            tk.Button(self.header, text=text, command=lambda p=page: self.show_page(p),
                      bg=color, fg="white", bd=0, activebackground=color, activeforeground="white",
                      cursor="hand2").pack(side="left", padx=4)

        # Right side: logout, name, notification bell
        tk.Button(self.header, text="Logout", command=self.logout, bg=color, fg="white", bd=1,
                  cursor="hand2", relief="solid").pack(side="right", padx=15)
        tk.Label(self.header, text=f"{get_person_name(self.username)} ({self.role})",
                 bg=color, fg="white").pack(side="right")
        self.draw_background_menu()
        unread_count = len([n for n in db.inbox if n.get("to") == self.username and not n.get("read")])
        bell_text = "\U0001F514" + (f" {unread_count}" if unread_count else "")
        tk.Button(self.header, text=bell_text, command=lambda: self.show_page(self.notifications_page),
                  bg=color, fg="white", bd=0, activebackground=color, cursor="hand2").pack(side="right", padx=10)

    def logout(self):
        self.username = None
        self.role = None
        self.show_page(self.home_page)
