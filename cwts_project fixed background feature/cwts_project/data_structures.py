"""DATA STRUCTURES (Activity 2): three ways to store and organise records.
Not used by the app yet. Phase 4 of docs/WORK_PLAN.md plugs them in.

QUICK GUIDE: which one should I use?
+-----------------+------------------------------+-------------------------------+---------------------------+
| Structure       | Think of it as...            | Best for                      | Planned use in this app   |
+-----------------+------------------------------+-------------------------------+---------------------------+
| RecordDictionary| A filing cabinet with labels | Finding a record by its ID    | Activities, reports, users|
| RecordList      | A notebook, page by page     | Keeping records in order      | Logs, history tables      |
| ServiceQueue    | A line at a counter (FIFO)   | Handling things in arrival    | Reports waiting for review|
|                 |                              | order                         |                           |
+-----------------+------------------------------+-------------------------------+---------------------------+

Big O = how the work grows as the data grows.  O(1) = always fast.  O(n) = slower as the list gets longer.
"""
from collections import deque


class RecordDictionary:
    """Stores records by ID (key) so you can find one instantly.
    Analogy: a filing cabinet. You do not read every folder, you go straight to the label.

    Example:
        activities = RecordDictionary()
        activities.add(1, {"title": "Tree Planting"})
        activities.get(1)        # {"title": "Tree Planting"}
        activities.get(99)       # None (not found)
    Speed: add, get, update, remove are all O(1). view_all is O(n).
    """

    def __init__(self):
        self.records = {}                  # key -> record

    def add(self, key, value):
        """Add a record. Returns False if the key is blank or already exists (no duplicates)."""
        if not key or key in self.records:
            return False
        self.records[key] = value
        return True

    def get(self, key):
        """Return the record for a key, or None if it is not found."""
        return self.records.get(key)

    def update(self, key, value):
        """Replace an existing record. Returns False if the key is not found."""
        if key not in self.records:
            return False
        self.records[key] = value
        return True

    def remove(self, key):
        """Delete a record and return it, or return None if it is not found."""
        return self.records.pop(key, None)

    def view_all(self):
        """Return all records as (key, value) pairs. Empty list if there are none."""
        return list(self.records.items())

    def is_empty(self):
        """True if there are no records."""
        return len(self.records) == 0

    def size(self):
        """How many records are stored."""
        return len(self.records)


class RecordList:
    """Keeps records in the order they were added (oldest first).
    Analogy: a notebook. New entries go on the last page; entry #0 is the first one written.

    Example:
        history = RecordList()
        history.add("Timed in")
        history.add("Timed out")
        history.get(0)           # "Timed in"
        history.get(5)           # None (no such position)
    Speed: add is O(1). get by position is O(1). remove is O(n) because it must search first.
    """

    def __init__(self):
        self.items = []

    def add(self, record):
        """Add a record to the end of the list."""
        self.items.append(record)

    def remove(self, record):
        """Remove a record and return it, or return None if it is not in the list."""
        if record not in self.items:
            return None
        self.items.remove(record)
        return record

    def get(self, index):
        """Return the record at a position (0 = first), or None if the position is invalid."""
        if index < 0 or index >= len(self.items):
            return None
        return self.items[index]

    def view_all(self):
        """Return a copy of all records (empty list if there are none)."""
        return list(self.items)

    def is_empty(self):
        """True if there are no records."""
        return len(self.items) == 0

    def size(self):
        """How many records are stored."""
        return len(self.items)


class ServiceQueue:
    """A waiting line: First In, First Out (FIFO). The one who arrived first is served first.
    Analogy: a line at a cashier. New people join at the back; the cashier serves the front.

    Example (pending reports waiting for an instructor):
        waiting = ServiceQueue()
        waiting.enqueue("Report 1")
        waiting.enqueue("Report 2")
        waiting.peek()           # "Report 1" (look, but do not remove)
        waiting.dequeue()        # "Report 1" (removed, now Report 2 is first)
    Speed: enqueue, dequeue and peek are all O(1).
    """

    def __init__(self):
        self.line = deque()                # deque is fast at adding to the back and removing from the front

    def enqueue(self, request):
        """Join the back of the line."""
        self.line.append(request)

    def dequeue(self):
        """Remove and return the request at the front, or None if the line is empty."""
        if not self.line:
            return None
        return self.line.popleft()

    def peek(self):
        """Look at the front request WITHOUT removing it (None if the line is empty)."""
        return self.line[0] if self.line else None

    def is_empty(self):
        """True if nobody is waiting."""
        return len(self.line) == 0

    def size(self):
        """How many requests are waiting."""
        return len(self.line)

    def to_list(self):
        """Return the waiting requests as a normal list, front first."""
        return list(self.line)
