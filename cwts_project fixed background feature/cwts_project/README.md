# CWTS Management System (Tkinter)

Desktop app for CWTS activity reporting and monitoring: time in/out, reports with photo proof, review and approval, attendance, evaluations, announcements and feedback.

**Run:** `python main.py` (Python 3.9+; Tkinter comes with Python)
**Optional:** `pip install qrcode[pil]` for the QR Code button
**Tests:** `python -m unittest discover tests`

## Where is the Admin Registration Code?

It is in **`settings.py`**, on the line `ADMIN_CODE = ...`. The default is **`ADMIN2026`**.

To use it: run the app, click **Admin Portal** (bottom of the home page), click **Register Admin**, then type the code in the *Admin Registration Code* box. Up to 3 admin accounts are allowed (`MAX_ADMINS` in `settings.py`).
To keep the code out of your source code, set an environment variable named `CWTS_ADMIN_CODE`. It overrides the default.

## Folder map

```
main.py              START HERE
settings.py          folders, admin code, colours
database.py          all data + save/load (JSON)
helpers.py           passwords, searching, formatting
data_structures.py   RecordDictionary, RecordList, ServiceQueue
algorithms.py        selection_sort, binary_search
window.py            main window, page switching, top menu
dashboard_background.py  dashboard background picture feature
widgets.py           reusable screen pieces (card, button, table...)
pages/               one file per group of screens
                       (student_management_pages = admin adds/edits students, section_pages = admin adds sections,
                        analytics_pages = All Students + per-section pages)
data/                cwts_data.json (database) and uploads/ (photos)
tests/  docs/  reference/
```

## Who can do what

| Feature | Student | Instructor | Admin |
|---|---|---|---|
| Add / edit students (menu: **Students**) | no | no | yes |
| Add / remove sections (menu: **Sections**) | no | no | yes |
| Analytics: "All Students" page + one page per section (menu: **Analytics**) | no | view only | view, add and edit students |

**Sections:** the admin adds sections on the **Sections** page. They become the choices in the Section drop-down when people register and when the admin adds or edits a student, and every section gets its own Analytics page (even if it has no students yet). A section cannot be removed while students or instructors still belong to it. Students with no section are listed under *No Section*. Names are not case-sensitive (`bsit 2-1` = `BSIT 2-1`).

**Upgrading old data:** the first time you run the app with an older `data/cwts_data.json`, the sections already typed by your users (for example `BSIT 2-1`) are turned into choices automatically.

**Security:** restricted pages check the user's role (`require_role` in `window.py`), so an instructor cannot open the Students or Sections pages even by accident.

## Dashboard background picture (admin sets it)

Only the **admin** can set the picture. It is shown on the **student** and **instructor** dashboards (the admin's own dashboard stays plain).

1. Log in as admin and click the picture button (top right of the menu bar).
2. Choose **Choose picture for student/instructor dashboards...** and pick a file. The admin dashboard then shows a *preview* so you can see the result.
3. **Stop preview** hides it on your dashboard again (students and instructors still see it). **Remove picture** removes it for everyone.

How it looks: the picture fills the window, a colour **gradient tint** is laid over it, and the cards and number boxes become see-through **glass** panels. Tkinter has no real transparency, so each panel shows its own cut-out of the picture mixed with the glass colour. The table inside a card stays solid white (a Tkinter limit).

**Easy to adjust (for developers):** open `settings.py` and look for *Dashboard background look*:

| Setting | What it does |
|---|---|
| `GRADIENT_DIRECTION` | `"vertical"` (top to bottom) or `"horizontal"` (left to right) |
| `BACKGROUND_TINT_TOP`, `BACKGROUND_TINT_BOTTOM` | the two colours of the gradient laid over the picture |
| `BACKGROUND_TINT_STRENGTH` | 0 = picture only, 1 = solid gradient |
| `GLASS_COLOR_TOP`, `GLASS_COLOR_BOTTOM` | the two colours of the glass cards |
| `GLASS_OPACITY` | 0 = cards invisible, 1 = solid cards. Lower = more picture shows through |
| `MAX_BACKGROUND_MB` | biggest picture file allowed |

Restart the app after changing them. The picture is saved in `data/backgrounds/` and the choice is stored in `app_settings` inside `data/cwts_data.json`. Needs Pillow (`pip install pillow`); PNG, JPG, GIF, BMP and WEBP work. The code is in `dashboard_background.py`.

## Data structures and algorithms (what each one does)

Not used by the app yet. `docs/WORK_PLAN.md` Phase 4 explains where to plug them in.

| Name | What it does | Real-life picture | Speed (Big O) | Planned use |
|---|---|---|---|---|
| `RecordDictionary` | Stores records by ID and finds one instantly | Filing cabinet with labels | O(1) add/get/update/remove | Activities, reports, users |
| `RecordList` | Keeps records in the order added | Notebook | O(1) add/get, O(n) remove | Logs and history |
| `ServiceQueue` | First in, first out line | Line at a cashier | O(1) enqueue/dequeue/peek | Reports waiting for review |
| `selection_sort` | Puts records in order (returns a new list) | Arranging cards in your hand | O(n^2) | "Sort by" on tables |
| `binary_search` | Finds a record in a **sorted** list by halving the search area | Looking up a word in a dictionary | O(log n) | "Find student" by name |

Each one is explained with an example inside `data_structures.py` and `algorithms.py`.

## Old name -> New name

**Files**

| Old | New |
|---|---|
| `config.py` | `settings.py` |
| `store.py` | `database.py` |
| `structures.py` | `data_structures.py` |
| `app.py` | `window.py` |
| `pages_public.py` | `pages/public_pages.py` |
| `pages_student.py` | `pages/student_pages.py` |
| `pages_staff.py` | `pages/staff_pages.py` |
| `pages_admin.py` | split into `pages/student_management_pages.py` and `pages/analytics_pages.py` |
| `pages_common.py` | `pages/shared_pages.py` |
| `cwts_data.json`, `uploads/` | `data/cwts_data.json`, `data/uploads/` |
| `_gitignore` | `.gitignore` |
| `frontend_original.py` | `reference/original_single_file_app.py` |

**Main functions**

| Old | New |
|---|---|
| `go()` | `show_page()` |
| `dashboard()` | `go_to_dashboard()` |
| `self.body` | `self.content` |
| `self.color` | `self.theme_color` |
| `Store` | `Database` |
| `find` / `fmt` / `hours_text` | `find_record` / `format_datetime` / `format_hours` |
| `person_name` / `activity_title` / `all_students` | `get_person_name` / `get_activity_title` / `get_all_students` |
| `title_label` / `card` / `label` / `button` | `add_title` / `add_card` / `add_label` / `add_button` |
| `entry` / `textbox` / `combo` | `add_entry` / `add_textbox` / `add_dropdown` |
| `stats` / `table` / `pill` | `add_stat_boxes` / `add_table` / `make_status_badge` |
| `admin_students_page` / `student_form_page` / `admin_analytics_page` | `students_page` / `student_form_page` / `analytics_page` |
| `review` / `show_qr` / `make_account` | `review_report` / `show_qr_code` / `build_account` |
| `active_session` / `activity_choices` | `get_active_session` / `get_activity_choices` |
| `report_rows` / `attendance_rows` | `build_report_rows` / `build_attendance_rows` |
| every page, e.g. `login`, `student_dashboard`, `report_form` | same name + `_page`, e.g. `login_page`, `student_dashboard_page`, `report_form_page` |
| colours `BG BLUE NAVY RED GRAY BORDER` | `COLOR_BACKGROUND COLOR_BLUE COLOR_NAVY COLOR_RED COLOR_MUTED COLOR_BORDER` |
| `UPLOAD_DIR` / `BASE_DIR` | `UPLOAD_FOLDER` / `PROJECT_FOLDER` |

Inside the pages, short names such as `rid`, `aid`, `rep`, `act`, `stu`, `pw` became `report_id`, `activity_id`, `report`, `activity`, `student`, `password_entry`.

## Learn more

Open **`docs/WORK_PLAN.md`** for IDE advice, a phased plan for learning and changing the code, and the data model.
