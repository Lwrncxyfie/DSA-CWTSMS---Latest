"""Small helper functions used by many pages: passwords, searching, formatting, opening files."""
import hashlib
import os
import webbrowser
from datetime import datetime
from database import db


# ---------- Passwords ----------
def hash_password(password):
    """Scramble a password so the real one is never saved. Returns 'salt$hash'."""
    salt = os.urandom(8).hex()
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100000).hex()
    return salt + "$" + hashed


def check_password(saved_password, typed_password):
    """True if the typed password matches the saved (scrambled) one."""
    salt, saved_hash = saved_password.split("$")
    typed_hash = hashlib.pbkdf2_hmac("sha256", typed_password.encode(), salt.encode(), 100000).hex()
    return typed_hash == saved_hash


# ---------- Finding records ----------
def find_record(records, **match):
    """Return the first record (dictionary) in the list that matches, or None.
    Example: find_record(db.reports, id=5)"""
    for record in records:
        if all(str(record.get(key)) == str(value) for key, value in match.items()):
            return record
    return None


def get_person_name(username):
    """Display name for a username (falls back to the username itself)."""
    person = db.users.get(username) or db.admins.get(username)
    return person["name"] if person else username


def get_activity_title(activity_id):
    """Title of an activity, or 'Activity #id' if it no longer exists."""
    activity = find_record(db.activities, id=activity_id)
    return activity["title"] if activity else f"Activity #{activity_id}"


def get_all_students():
    return [user for user in db.users.values() if user["role"] == "student"]


# ---------- Sections (groups of students such as "BSIT 2-1") ----------
NO_SECTION = "No Section"


def get_section_of(user):
    """The section name of a user. Blank sections are called 'No Section'."""
    return (user.get("section") or "").strip() or NO_SECTION


def get_section_options():
    """The section choices for drop-downs, A to Z: the sections the admin added, plus any section
    a person still has. 'bsit 2-1' and 'BSIT 2-1' count as the same section."""
    names = {}
    for name in db.sections:
        names.setdefault(name.lower(), name)
    for user in db.users.values():
        name = (user.get("section") or "").strip()
        if name:
            names.setdefault(name.lower(), name)
    return sorted(names.values(), key=str.lower)


def get_section_names():
    """Sections shown in Analytics: every section choice (even empty ones), then 'No Section'
    if some student has no section."""
    names = get_section_options()
    if any(get_section_of(s) == NO_SECTION for s in get_all_students()):
        names.append(NO_SECTION)
    return names


def get_students_in_section(section_name):
    """The students that belong to one section."""
    return [s for s in get_all_students() if get_section_of(s).lower() == section_name.lower()]


def get_report_counts(students):
    """Reports per student: returns {username: (submitted, approved)}."""
    counts = {s["username"]: [0, 0] for s in students}
    for report in db.reports:
        if report["student"] in counts:
            counts[report["student"]][0] += 1
            if report["status"] == "Approved":
                counts[report["student"]][1] += 1
    return {username: tuple(pair) for username, pair in counts.items()}


# ---------- Formatting ----------
def format_datetime(value):
    """'2026-10-05T14:30:00' -> 'Oct 05, 2026 02:30 PM'"""
    if not value:
        return ""
    try:
        return datetime.fromisoformat(str(value)).strftime("%b %d, %Y %I:%M %p")
    except ValueError:
        return str(value)


def format_hours(hours):
    """2.5 -> '2.50'.  None -> '-'"""
    return "%.2f" % hours if hours is not None else "-"


# ---------- Files ----------
def open_file(path):
    """Open a file with the computer's default program."""
    try:
        os.startfile(path)                       # Windows
    except AttributeError:
        webbrowser.open("file://" + path)        # Mac / Linux


# ---------- Pictures ----------
def fit_image_to_size(image, width, height):
    """Make a Pillow image fill a width x height area without stretching ("cover"):
    scale it up/down until it covers the area, then cut off the extra from the centre."""
    from PIL import Image
    width, height = max(1, int(width)), max(1, int(height))
    scale = max(width / image.width, height / image.height)
    new_size = (max(width, round(image.width * scale)), max(height, round(image.height * scale)))
    image = image.resize(new_size, Image.LANCZOS)
    left, top = (image.width - width) // 2, (image.height - height) // 2
    return image.crop((left, top, left + width, top + height))


def make_gradient(width, height, color_top, color_bottom, direction="vertical"):
    """A Pillow image that fades from color_top to color_bottom (colours like "#3c25eb").
    direction="vertical" fades top to bottom, "horizontal" fades left to right."""
    from PIL import Image
    width, height = max(1, int(width)), max(1, int(height))
    start = [int(color_top[i:i + 2], 16) for i in (1, 3, 5)]
    end = [int(color_bottom[i:i + 2], 16) for i in (1, 3, 5)]
    length = width if direction == "horizontal" else height
    steps = [tuple(round(a + (b - a) * i / max(1, length - 1)) for a, b in zip(start, end)) for i in range(length)]
    strip = Image.new("RGB", (length, 1) if direction == "horizontal" else (1, length))
    strip.putdata(steps)
    return strip.resize((width, height), Image.NEAREST)       # stretch the 1-pixel strip across the picture
