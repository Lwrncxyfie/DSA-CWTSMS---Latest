"""Settings: file locations, admin rules and colours.
Change the look or the limits of the app here."""
import os

# ----- Where files are kept -----
PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FOLDER = os.path.join(PROJECT_FOLDER, "data")
DATA_FILE = os.path.join(DATA_FOLDER, "cwts_data.json")   # the "database"
UPLOAD_FOLDER = os.path.join(DATA_FOLDER, "uploads")      # report photos and QR images
BACKGROUND_FOLDER = os.path.join(DATA_FOLDER, "backgrounds")   # dashboard background pictures
MAX_BACKGROUND_MB = 10                                    # biggest background picture allowed

# ----- Admin rules -----
# ADMIN REGISTRATION CODE: type this code on the "Admin Registration" screen
# (Home > Admin Portal > Register Admin) to create an administrator account.
# To keep it secret, set an environment variable named CWTS_ADMIN_CODE instead.
ADMIN_CODE = os.environ.get("CWTS_ADMIN_CODE", "ADMIN2026")
MAX_ADMINS = 3                      # how many admin accounts are allowed

# ----- Colours -----
COLOR_BACKGROUND = "#f4f6f9"        # page background
COLOR_BLUE = "#3c25eb"              # main colour (students and instructors)
COLOR_NAVY = "#1b2a47"              # main colour (admin portal)
COLOR_RED = "#dc2626"               # danger buttons (Reject, Time Out)
COLOR_MUTED = "#b80000"             # small hint text and secondary buttons (currently dark red)
COLOR_BORDER = "#e2e8f0"            # thin lines around cards

# Badge colours for report status: (background, text)
STATUS_COLORS = {
    "Approved": ("#58ff92", "#166534"),
    "Pending": ("#fef9c3", "#854d0e"),
    "Rejected": ("#fee2e2", "#991b1b"),
}

# ----- Dashboard background look (the admin picks the picture; these control how it looks) -----
# The picture is covered by a colour GRADIENT ("tint"), then the cards float on top as see-through "glass".
GRADIENT_DIRECTION = "vertical"       # "vertical" (top to bottom) or "horizontal" (left to right)

BACKGROUND_TINT_TOP = "#3c25eb"       # gradient colour over the picture: start
BACKGROUND_TINT_BOTTOM = "#1b2a47"    # gradient colour over the picture: end
BACKGROUND_TINT_STRENGTH = 0.30       # 0 = picture only, 1 = solid gradient (picture hidden)

GLASS_COLOR_TOP = "#ffffff"           # gradient colour of the cards: start
GLASS_COLOR_BOTTOM = "#ffffff"        # gradient colour of the cards: end
GLASS_OPACITY = 0.93                  # 0 = cards invisible, 1 = solid cards (picture hidden behind them)
