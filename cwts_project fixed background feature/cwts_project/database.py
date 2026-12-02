"""The Database class: holds every record in memory and saves/loads them as a JSON file.
Every other file imports the ONE shared object at the bottom: `db`."""
import json
import os
import threading
from settings import DATA_FILE, UPLOAD_FOLDER


class Database:
    # Records stored by a key (for example users by username)
    DICT_NAMES = ["users", "admins", "hours", "counters", "app_settings"]   # app_settings = admin choices, e.g. the dashboard picture
    # Records stored in the order they were added
    LIST_NAMES = ["attendance", "reports", "documents", "activities",
                  "inbox", "feedback", "announcements", "evaluations",
                  "sections"]      # sections = the section names the admin added (drop-down choices)

    def __init__(self):
        for name in self.DICT_NAMES:
            setattr(self, name, {})
        for name in self.LIST_NAMES:
            setattr(self, name, [])
        self.photo_fingerprints = set()     # photo hashes, used to catch duplicate photos
        self._lock = threading.Lock()

    def next_id(self, kind):
        """Give the next number for a kind of record: "act", "att", "rep" or "anc"."""
        self.counters[kind] = self.counters.get(kind, 0) + 1
        return self.counters[kind]

    def save(self):
        """Write everything to the JSON file.
        It writes to a temporary file first so a crash cannot damage the real file."""
        with self._lock:
            data = {name: getattr(self, name) for name in self.DICT_NAMES + self.LIST_NAMES}
            data["photo_fingerprints"] = sorted(self.photo_fingerprints)
            temp_file = DATA_FILE + ".tmp"
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            os.replace(temp_file, DATA_FILE)

    def load(self):
        """Create the folders if needed, then read the JSON file back into memory."""
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        if not os.path.exists(DATA_FILE):
            return
        with open(DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
        for name in self.DICT_NAMES:
            getattr(self, name).update(data.get(name, {}))
        for name in self.LIST_NAMES:
            getattr(self, name).extend(data.get(name, []))
        self.photo_fingerprints.update(data.get("photo_fingerprints", []))
        if "sections" not in data:
            self.seed_sections_from_users()
        self.adopt_old_background()

    def adopt_old_background(self):
        """Older versions saved a picture per user. Keep the first one found as the shared dashboard picture."""
        if "dashboard_background" in self.app_settings:
            return
        for account in list(self.admins.values()) + list(self.users.values()):
            if account.get("background"):
                self.app_settings["dashboard_background"] = account["background"]
                return

    def seed_sections_from_users(self):
        """First run after this feature was added: turn the sections people already typed into choices."""
        for user in self.users.values():
            name = (user.get("section") or "").strip()
            if name and name.lower() not in [s.lower() for s in self.sections]:
                self.sections.append(name)
        self.sections.sort(key=str.lower)


db = Database()    # the one shared database
db.load()
