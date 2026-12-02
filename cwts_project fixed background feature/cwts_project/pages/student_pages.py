"""Student pages: dashboard, time in/out, attendance log, reports.
Also holds two table-row builders that the staff pages reuse."""
import hashlib
import os
import shutil
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, filedialog
from settings import COLOR_BACKGROUND, COLOR_RED, COLOR_MUTED, UPLOAD_FOLDER
from database import db
from helpers import get_person_name, get_activity_title, format_datetime, format_hours


class StudentPages:
    # ---------- Small helpers ----------
    def get_active_session(self, username):
        """The student's attendance record that has a time in but no time out yet (or None)."""
        return next((a for a in db.attendance if a["student"] == username and not a.get("time_out")), None)

    def get_activity_choices(self):
        """Drop-down choices such as '1 - Lighting of the Belen'."""
        return [f"{a['id']} - {a['title']}" for a in db.activities]

    def build_report_rows(self, reports, with_student=False):
        """Turn reports into table rows. with_student=True adds a Student column first."""
        rows = []
        for report in reports:
            student_column = (get_person_name(report["student"]),) if with_student else ()
            values = student_column + (report["title"], get_activity_title(report["activity_id"]),
                                       report["date"], report["status"], format_datetime(report["created"]))
            rows.append((report["id"], values))
        return rows

    def build_attendance_rows(self, records, with_student=False):
        """Turn attendance records into table rows. with_student=True adds a Student column first."""
        rows = []
        for record in records:
            student_column = (get_person_name(record["student"]),) if with_student else ()
            time_out = format_datetime(record["time_out"]) if record["time_out"] else "In Progress"
            values = student_column + (get_activity_title(record["activity_id"]), format_datetime(record["time_in"]),
                                       time_out, format_hours(record["hours"]))
            rows.append((record["id"], values))
        return rows

    # ---------- Dashboard ----------
    def student_dashboard_page(self):
        username = self.username
        my_reports = [r for r in db.reports if r["student"] == username]
        active = self.get_active_session(username)

        self.add_title("Student Dashboard")
        self.add_stat_boxes([("%.2f" % db.hours.get(username, 0.0), "Total Service Hours"),
                             (len(my_reports), "Reports Submitted"),
                             (format_datetime(active["time_in"]) if active else "None", "Active Time-In")])

        # Time in / time out box
        card = self.add_card()
        self.add_label(card, "Active Activity Time In / Time Out", bold=True, size=12)
        if active:
            self.add_label(card, f"Timed in at: {format_datetime(active['time_in'])}")
            self.add_button(card, "Time Out Now", self.time_out, color=COLOR_RED, pady=(6, 0))
        else:
            choice = self.add_dropdown(card, "Select Activity", self.get_activity_choices())
            self.add_button(card, "Time In Now", lambda: self.time_in(choice.get()), pady=(8, 0))

        # Recent reports
        card = self.add_card(fill="both", expand=True)
        self.add_label(card, "Recent Activity Reports", bold=True, size=12)
        rows = [(r["id"], (r["title"], r["date"], r["area"], r["status"])) for r in my_reports[:5]]
        self.add_table(card, [("Title", 300), ("Date", 120), ("Area (sq.m)", 100), ("Status", 100)], rows,
                       on_open=lambda report_id: self.show_page(self.report_detail_page, int(report_id)),
                       empty_text="No reports submitted yet.")
        self.add_label(card, "Double-click a report to view it.", muted=True, size=8)

    # ---------- Time in / time out ----------
    def time_in(self, choice):
        if not choice:
            return messagebox.showerror("Time In", "Please select an activity.")
        if self.get_active_session(self.username):
            return messagebox.showerror("Time In", "You are already timed in to an activity.")
        db.attendance.append({"id": db.next_id("att"), "student": self.username,
                              "activity_id": choice.split(" - ")[0],
                              "time_in": datetime.now().isoformat(), "time_out": None, "hours": None})
        db.save()
        messagebox.showinfo("Time In", "Timed in successfully!")
        self.show_page(self.student_dashboard_page)

    def time_out(self):
        username = self.username
        record = self.get_active_session(username)
        if record:
            now = datetime.now()
            seconds = (now - datetime.fromisoformat(record["time_in"])).total_seconds()
            hours = max(0.0, seconds / 3600)
            record["time_out"], record["hours"] = now.isoformat(), hours
            db.hours[username] = db.hours.get(username, 0.0) + hours
            db.save()
            messagebox.showinfo("Time Out", f"Timed out. Service hours recorded: {hours:.2f} hrs.")
        self.show_page(self.student_dashboard_page)

    def student_attendance_page(self):
        self.add_title("My Attendance Log")
        card = self.add_card(fill="both", expand=True)
        mine = [a for a in db.attendance if a["student"] == self.username]
        self.add_table(card, [("Activity", 300), ("Time In", 200), ("Time Out", 200), ("Hours", 80)],
                       self.build_attendance_rows(mine), empty_text="No attendance history found.", height=15)

    # ---------- Reports ----------
    def student_reports_page(self):
        self.add_title("My Activity Reports")
        button_row = tk.Frame(self.content, bg=COLOR_BACKGROUND)
        button_row.pack(fill="x", pady=(0, 8))
        self.add_button(button_row, "+ Submit New Report", self.report_form_page, side="left")

        card = self.add_card(fill="both", expand=True)
        mine = [r for r in db.reports if r["student"] == self.username]
        self.add_table(card, [("Title", 250), ("Activity", 250), ("Date", 100), ("Status", 90), ("Submitted", 180)],
                       self.build_report_rows(mine),
                       on_open=lambda report_id: self.show_page(self.report_detail_page, int(report_id)),
                       empty_text="No reports submitted.", height=15)
        self.add_label(card, "Double-click a report to view it.", muted=True, size=8)

    def report_form_page(self):
        self.add_title("Submit Activity Report")
        card = self.add_card()
        activity_choice = self.add_dropdown(
            card, "Activity", [f"{a['id']} - {a['title']} (Limit: {a['area_limit']} sq. m)" for a in db.activities])
        title_entry = self.add_entry(card, "Report Title")

        # Date and area side by side
        row = tk.Frame(card, bg="white")
        row.pack(fill="x")
        left = tk.Frame(row, bg="white")
        right = tk.Frame(row, bg="white")
        left.pack(side="left", fill="x", expand=True, padx=(0, 8))
        right.pack(side="left", fill="x", expand=True)
        date_entry = self.add_entry(left, "Activity Date (YYYY-MM-DD)", datetime.now().strftime("%Y-%m-%d"))
        area_entry = self.add_entry(right, "Area Covered (sq. m)")
        description_box = self.add_textbox(card, "What was done")

        # Photo picker
        chosen_photos = []                       # full paths of the chosen photos
        self.add_label(card, "Photos (required) - duplicate photos will be rejected", bold=True, size=9, pady=(8, 0))
        photo_label = self.add_label(card, "No photos selected.", muted=True)

        def choose_photos():
            files = filedialog.askopenfilenames(filetypes=[("Images", "*.png *.jpg *.jpeg *.gif *.bmp *.webp")])
            if files:
                chosen_photos[:] = list(files)
                photo_label.config(text=", ".join(os.path.basename(p) for p in chosen_photos))

        self.add_button(card, "Choose Photos...", choose_photos, color=COLOR_MUTED, pady=(4, 0))

        def submit_report():
            # 1. Check the date and area
            try:
                datetime.strptime(date_entry.get(), "%Y-%m-%d")
                area = float(area_entry.get())
                assert area > 0
            except (ValueError, AssertionError):
                return messagebox.showerror("Report", "Please enter a valid date (YYYY-MM-DD) and an area greater than 0.")
            # 2. Check nothing is empty
            description = description_box.get("1.0", "end").strip()
            if not (activity_choice.get() and title_entry.get().strip() and description and chosen_photos):
                return messagebox.showerror("Report", "Please fill in all fields and choose at least one photo.")
            # 3. Make a "fingerprint" (MD5 hash) of each photo. Same fingerprint as before = duplicate.
            fingerprints = []
            for path in chosen_photos:
                with open(path, "rb") as f:
                    fingerprints.append(hashlib.md5(f.read()).hexdigest())
            if any(fp in db.photo_fingerprints for fp in fingerprints):
                return messagebox.showerror("Report", "Duplicate photo detected. Please upload unique images.")
            # 4. Save the photos and the report
            report_id = db.next_id("rep")
            for path, fingerprint in zip(chosen_photos, fingerprints):
                db.photo_fingerprints.add(fingerprint)
                saved_name = f"{report_id}_photo_{os.path.basename(path)}".replace(" ", "_")
                shutil.copy(path, os.path.join(UPLOAD_FOLDER, saved_name))
                db.documents.append({"report_id": report_id, "kind": "photo",
                                     "original": os.path.basename(path), "stored": saved_name})
            db.reports.append({"id": report_id, "student": self.username,
                               "activity_id": activity_choice.get().split(" - ")[0],
                               "title": title_entry.get().strip(), "date": date_entry.get(), "area": area,
                               "description": description, "status": "Pending",
                               "created": datetime.now().isoformat(), "comments": []})
            db.save()
            messagebox.showinfo("Report", "Report submitted successfully!")
            self.show_page(self.student_reports_page)

        self.add_button(card, "Submit Report", submit_report, pady=(12, 0))
