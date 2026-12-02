"""Pages used by every role: announcements, feedback, notifications."""
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
from settings import COLOR_MUTED
from database import db
from helpers import get_person_name, format_datetime


class SharedPages:
    def announcements_page(self):
        self.add_title("Announcements")

        # Only instructors and admins can post
        if self.role in ("instructor", "admin"):
            card = self.add_card()
            title_entry = self.add_entry(card, "Title")
            message_box = self.add_textbox(card, "Message", height=3)

            def post():
                title = title_entry.get().strip()
                message = message_box.get("1.0", "end").strip()
                if not (title and message):
                    return messagebox.showerror("Announcement", "Please enter a title and a message.")
                db.announcements.append({"id": db.next_id("anc"), "title": title, "body": message,
                                         "author": self.username, "author_role": self.role,
                                         "created": datetime.now().isoformat()})
                db.save()
                self.show_page(self.announcements_page)

            self.add_button(card, "Post Announcement", post, pady=(10, 0))

        # The list of announcements (newest first)
        board = tk.Text(self.content, wrap="word", relief="solid", bd=1, font=("Segoe UI", 10), padx=10, pady=8)
        board.tag_configure("heading", font=("Segoe UI", 13, "bold"))
        board.tag_configure("muted", foreground=COLOR_MUTED)
        for item in reversed(db.announcements):
            board.insert("end", item["title"] + "\n", "heading")
            board.insert("end", item["body"] + "\n")
            posted = f"Posted by {get_person_name(item['author'])} on {format_datetime(item['created'])}\n\n"
            board.insert("end", posted, "muted")
        if not db.announcements:
            board.insert("end", "No announcements yet.", "muted")
        board.configure(state="disabled")          # read-only
        board.pack(fill="both", expand=True, pady=8)

    def feedback_page(self):
        self.add_title("Feedback & Suggestions")
        card = self.add_card()
        kind_choice = self.add_dropdown(card, "Type", ["Feedback", "Suggestion"], "Feedback")
        message_box = self.add_textbox(card, "Message", height=3)

        def send():
            message = message_box.get("1.0", "end").strip()
            if not message:
                return messagebox.showerror("Feedback", "Please type a message.")
            db.feedback.append({"from": self.username, "role": self.role, "kind": kind_choice.get(),
                                "message": message, "created": datetime.now().isoformat()})
            db.save()
            messagebox.showinfo("Feedback", "Feedback sent!")
            self.show_page(self.feedback_page)

        self.add_button(card, "Send", send, pady=(10, 0))

        # Students see only their own feedback. Instructors and admins see everything.
        visible = [f for f in db.feedback if self.role != "student" or f["from"] == self.username]
        card = self.add_card(fill="both", expand=True)
        self.add_label(card, "History", bold=True, size=12)
        rows = [(i, (format_datetime(f["created"]), f["kind"], f["message"]))
                for i, f in enumerate(reversed(visible))]
        self.add_table(card, [("Date", 180), ("Type", 100), ("Message", 600)], rows, empty_text="No entries.")

    def notifications_page(self):
        self.add_title("Notifications")
        mine = [n for n in db.inbox if n.get("to") == self.username]
        card = self.add_card(fill="both", expand=True)
        if not mine:
            self.add_label(card, "No notifications.", muted=True)
        for note in reversed(mine):
            self.add_label(card, f"{format_datetime(note['at'])}:  {note['message']}", pady=3)
            note["read"] = True                    # mark as read
        db.save()
        self.draw_header()                         # refresh the unread number on the bell
