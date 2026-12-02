"""Instructor and admin pages: reports review, attendance, activities, QR code, evaluations."""
import os
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from settings import COLOR_BACKGROUND, COLOR_RED, COLOR_MUTED, COLOR_BORDER, UPLOAD_FOLDER
from database import db
from helpers import find_record, get_person_name, get_activity_title, format_datetime, open_file, get_all_students

try:                                    # the QR code library is optional
    import qrcode
except ImportError:
    qrcode = None


class StaffPages:
    # ---------- Dashboard and lists ----------
    def staff_dashboard_page(self):
        pending = [r for r in db.reports if r["status"] == "Pending"]
        self.add_title(("Administrator" if self.role == "admin" else "Instructor") + " Dashboard")
        self.add_stat_boxes([(len(get_all_students()), "Students"), (len(db.activities), "Activities"),
                             (len(db.reports), "Total Reports"), (len(pending), "Pending Review")])

        card = self.add_card(fill="both", expand=True)
        self.add_label(card, "Pending Reports Needing Review", bold=True, size=12)
        rows = [(r["id"], (get_person_name(r["student"]), r["title"], format_datetime(r["created"])))
                for r in pending]
        self.add_table(card, [("Student", 200), ("Report Title", 350), ("Submitted", 200)], rows,
                       on_open=lambda report_id: self.show_page(self.report_detail_page, int(report_id)),
                       empty_text="No pending reports!")
        self.add_label(card, "Double-click a report to review it.", muted=True, size=8)

    def staff_reports_page(self):
        self.add_title("Student Reports Management")
        card = self.add_card(fill="both", expand=True)
        columns = [("Student", 160), ("Title", 250), ("Activity", 220), ("Date", 90), ("Status", 90), ("Submitted", 160)]
        self.add_table(card, columns, self.build_report_rows(db.reports, with_student=True),
                       on_open=lambda report_id: self.show_page(self.report_detail_page, int(report_id)),
                       empty_text="No reports found.", height=15)
        self.add_label(card, "Double-click a report to view/review it.", muted=True, size=8)

    def staff_attendance_page(self):
        self.add_title("Attendance Log")
        card = self.add_card(fill="both", expand=True)
        columns = [("Student", 200), ("Activity", 250), ("Time In", 180), ("Time Out", 180), ("Hours", 70)]
        self.add_table(card, columns, self.build_attendance_rows(db.attendance, with_student=True),
                       empty_text="No attendance logs found.", height=15)

    # ---------- One report ----------
    def report_detail_page(self, report_id):
        report = find_record(db.reports, id=report_id)

        # Title and status badge
        header = tk.Frame(self.content, bg=COLOR_BACKGROUND)
        header.pack(fill="x")
        tk.Label(header, text=report["title"], bg=COLOR_BACKGROUND, font=("Segoe UI", 18, "bold")).pack(side="left")
        self.make_status_badge(header, report["status"]).pack(side="left", padx=10)

        row = tk.Frame(self.content, bg=COLOR_BACKGROUND)
        row.pack(fill="x", pady=8)

        # Left box: details and comments
        details = tk.Frame(row, bg="white", highlightbackground=COLOR_BORDER, highlightthickness=1, padx=15, pady=12)
        details.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.add_label(details, "Details", bold=True, size=12)
        self.add_label(details, f"Student: {get_person_name(report['student'])}\n"
                                f"Activity: {get_activity_title(report['activity_id'])}\n"
                                f"Date: {report['date']}\nArea: {report['area']} sq. m")
        self.add_label(details, report["description"], pady=(8, 0))
        for comment in report["comments"]:
            self.add_label(details, f"{get_person_name(comment['by'])} ({comment['role']}): {comment['text']}",
                           muted=True, pady=(4, 0))

        # Right box: photo files
        proof = tk.Frame(row, bg="white", highlightbackground=COLOR_BORDER, highlightthickness=1, padx=15, pady=12)
        proof.pack(side="left", fill="both", expand=True)
        self.add_label(proof, "Proof Files", bold=True, size=12)
        photos = [d for d in db.documents if d["report_id"] == report_id and d["kind"] == "photo"]
        for photo in photos:
            path = os.path.join(UPLOAD_FOLDER, photo["stored"])
            self.add_button(proof, f"Open {photo['original']}", lambda p=path: open_file(p),
                            color=COLOR_MUTED, side="top", anchor="w", pady=2)
        if not photos:
            self.add_label(proof, "No photos.", muted=True)

        # Approve / Reject (staff only)
        if self.role in ("instructor", "admin"):
            card = self.add_card()
            self.add_label(card, "Review & Action", bold=True, size=12)
            comment_box = self.add_textbox(card, "Comment / Remarks")
            buttons = tk.Frame(card, bg="white")
            buttons.pack(anchor="w", pady=(10, 0))
            self.add_button(buttons, "Approve",
                            lambda: self.review_report(report_id, "Approved", comment_box.get("1.0", "end")), side="left")
            self.add_button(buttons, "Reject",
                            lambda: self.review_report(report_id, "Rejected", comment_box.get("1.0", "end")),
                            color=COLOR_RED, side="left")

    def review_report(self, report_id, status, comment):
        """Set the report to Approved or Rejected, save the comment and notify the student."""
        report = find_record(db.reports, id=report_id)
        report["status"] = status
        now = datetime.now().isoformat()
        if comment.strip():
            report["comments"].append({"by": self.username, "role": self.role, "text": comment.strip(), "at": now})
        db.inbox.append({"to": report["student"], "message": f"Your report '{report['title']}' was {status}.",
                         "read": False, "at": now})
        db.save()
        messagebox.showinfo("Review", f"Report status updated to {status}.")
        self.show_page(self.report_detail_page, report_id)

    # ---------- Activities ----------
    def staff_activities_page(self):
        self.add_title("Activities Management")
        button_row = tk.Frame(self.content, bg=COLOR_BACKGROUND)
        button_row.pack(fill="x", pady=(0, 8))

        card = self.add_card(fill="both", expand=True)
        rows = [(a["id"], (a["title"], a["location"], a["area_limit"], a["max_participants"], a["goal"]))
                for a in db.activities]
        table = self.add_table(card, [("Title", 220), ("Location", 180), ("Limit (sq.m)", 90), ("Max", 60), ("Goal", 380)],
                               rows, empty_text="No activities found.", height=14)

        def with_selected_activity(action):
            """Run action(activity_id) for the selected row, or ask the user to select one."""
            if table is None or not table.selection():
                return messagebox.showinfo("Activities", "Please select an activity first.")
            action(int(table.selection()[0]))

        self.add_button(button_row, "+ Add New Activity", lambda: self.show_page(self.activity_form_page, None), side="left")
        self.add_button(button_row, "Edit Selected",
                        lambda: with_selected_activity(lambda aid: self.show_page(self.activity_form_page, aid)),
                        color=COLOR_MUTED, side="left")
        self.add_button(button_row, "QR Code", lambda: with_selected_activity(self.show_qr_code),
                        color=COLOR_MUTED, side="left")

    def show_qr_code(self, activity_id):
        if qrcode is None:
            return messagebox.showerror("QR Code", "QR code library not installed.\nRun: pip install qrcode[pil]")
        path = os.path.join(UPLOAD_FOLDER, f"qr_{activity_id}.png")
        qrcode.make(f"CWTS-ACTIVITY-{activity_id}").save(path)
        window = tk.Toplevel(self)
        window.title(f"QR Code - {get_activity_title(activity_id)}")
        image = tk.PhotoImage(file=path)
        picture = tk.Label(window, image=image)
        picture.image = image                # keep a reference, or Tkinter drops the picture
        picture.pack(padx=20, pady=20)

    def activity_form_page(self, activity_id):
        """Add a new activity (activity_id=None) or edit an existing one."""
        activity = find_record(db.activities, id=activity_id) if activity_id else None
        self.add_title(("Edit" if activity else "Add") + " Activity")
        card = self.add_card()
        title_entry = self.add_entry(card, "Title", activity["title"] if activity else "")
        goal_box = self.add_textbox(card, "Goal / Expected Outcome", activity["goal"] if activity else "")
        location_entry = self.add_entry(card, "Location", activity["location"] if activity else "")
        start_entry = self.add_entry(card, "Start (YYYY-MM-DD HH:MM)", activity["start"].replace("T", " ") if activity else "")
        end_entry = self.add_entry(card, "End (YYYY-MM-DD HH:MM)", activity["end"].replace("T", " ") if activity else "")
        limit_entry = self.add_entry(card, "Area Limit (sq. m)", activity["area_limit"] if activity else "")
        max_entry = self.add_entry(card, "Max Participants", activity["max_participants"] if activity else "")

        def save():
            try:
                data = {"title": title_entry.get().strip(),
                        "goal": goal_box.get("1.0", "end").strip(),
                        "location": location_entry.get().strip(),
                        "start": datetime.strptime(start_entry.get(), "%Y-%m-%d %H:%M").strftime("%Y-%m-%dT%H:%M"),
                        "end": datetime.strptime(end_entry.get(), "%Y-%m-%d %H:%M").strftime("%Y-%m-%dT%H:%M"),
                        "area_limit": float(limit_entry.get()),
                        "max_participants": int(max_entry.get())}
                assert data["title"] and data["goal"] and data["location"]
            except (ValueError, AssertionError):
                return messagebox.showerror("Activity", "Please fill in all fields correctly (dates: YYYY-MM-DD HH:MM).")
            if activity:
                activity.update(data)
            else:
                data.update({"id": db.next_id("act"), "created_by": self.username})
                db.activities.append(data)
            db.save()
            messagebox.showinfo("Activity", "Activity saved!")
            self.show_page(self.staff_activities_page)

        self.add_button(card, "Save Activity", save, pady=(12, 0))

    # ---------- Evaluations ----------
    def evaluations_page(self):
        self.add_title("Evaluate Student Involvement")
        card = self.add_card()
        student_choice = self.add_dropdown(card, "Student", [f"{s['username']} - {s['name']}" for s in get_all_students()])
        rating_choice = self.add_dropdown(card, "Rating",
                                          ["5 - Excellent", "4 - Very Good", "3 - Good", "2 - Fair", "1 - Poor"],
                                          "5 - Excellent")
        remarks_entry = self.add_entry(card, "Remarks")

        def save():
            if not student_choice.get() or not remarks_entry.get().strip():
                return messagebox.showerror("Evaluation", "Please choose a student and enter remarks.")
            db.evaluations.append({"student": student_choice.get().split(" - ")[0], "evaluator": self.username,
                                   "rating": int(rating_choice.get()[0]), "remarks": remarks_entry.get().strip(),
                                   "created": datetime.now().isoformat()})
            db.save()
            messagebox.showinfo("Evaluation", "Evaluation saved.")
            self.show_page(self.evaluations_page)

        self.add_button(card, "Save Evaluation", save, pady=(12, 0))

        card = self.add_card(fill="both", expand=True)
        self.add_label(card, "Evaluation History", bold=True, size=12)
        rows = [(i, (get_person_name(e["student"]), e["rating"], e["remarks"], format_datetime(e["created"])))
                for i, e in enumerate(reversed(db.evaluations))]
        self.add_table(card, [("Student", 200), ("Rating", 70), ("Remarks", 450), ("Date", 180)], rows,
                       empty_text="No evaluations yet.")
