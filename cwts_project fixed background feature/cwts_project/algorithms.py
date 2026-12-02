"""ALGORITHMS (Activity 3): step-by-step methods for sorting and searching records.
Not used by the app yet. Phase 4 of docs/WORK_PLAN.md plugs them into the tables and the student search.

QUICK GUIDE
+------------------+-----------------------------------------+-----------+------------------------------+
| Algorithm        | What it does                            | Big O     | Planned use in this app      |
+------------------+-----------------------------------------+-----------+------------------------------+
| selection_sort   | Puts records in order (A-Z, newest...)  | O(n^2)    | "Sort by" in the tables      |
| binary_search    | Finds one record in a SORTED list fast  | O(log n)  | "Find student" by name       |
+------------------+-----------------------------------------+-----------+------------------------------+

IMPORTANT: always sort first, then binary-search. Binary search gives wrong answers on an unsorted list.
Both functions take get_key: a small function that says WHICH value to compare.
    get_key=lambda student: student["name"]      # compare by name
"""


def selection_sort(records, get_key=lambda x: x, reverse=False):
    """Sort records. Returns a NEW sorted list; the original list is not changed.

    How it works (like arranging cards in your hand):
      1. Look through the whole list and pick the smallest item.
      2. Swap it into the first position.
      3. Repeat for the rest of the list (second position, third position, ...).

    reverse=False -> smallest first (A to Z, 1 to 9).   reverse=True -> largest first (Z to A).
    Big O: O(n^2). Fine for the small lists in this app, slow for thousands of records.

    Example:
        students = [{"name": "Kei"}, {"name": "Ana"}]
        selection_sort(students, get_key=lambda s: s["name"])   # Ana, then Kei
    """
    result = list(records)                      # copy, so the caller's list stays unchanged
    count = len(result)
    for start in range(count - 1):
        best = start                            # position of the smallest (or largest) item so far
        for other in range(start + 1, count):
            other_key, best_key = get_key(result[other]), get_key(result[best])
            is_better = (other_key > best_key) if reverse else (other_key < best_key)
            if is_better:
                best = other
        result[start], result[best] = result[best], result[start]     # swap into place
    return result


def binary_search(records, key, get_key=lambda x: x):
    """Find a record in a SORTED list. Returns its position (index), or -1 if not found.

    How it works (like guessing a number from 1 to 100, or looking up a word in a dictionary):
      1. Look at the MIDDLE item.
      2. If it matches, done.
      3. If your key is bigger, throw away the left half. If smaller, throw away the right half.
      4. Repeat on the half that is left, until you find it or nothing is left.

    The list must already be sorted by the same value that get_key returns.
    Big O: O(log n). A list of 1,000,000 records needs only about 20 steps.

    Example:
        names = ["Ana", "Ben", "Kei", "Lia"]
        binary_search(names, "Kei")      # 2
        binary_search(names, "Zed")      # -1
    """
    low, high = 0, len(records) - 1             # empty list: the loop never runs, so -1 is returned
    while low <= high:
        middle = (low + high) // 2
        middle_value = get_key(records[middle])
        if middle_value == key:
            return middle
        if middle_value < key:
            low = middle + 1                    # search the right half
        else:
            high = middle - 1                   # search the left half
    return -1
