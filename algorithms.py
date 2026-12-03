"""Linear search and merge sort, implemented manually."""

def linear_search(items, target, key=lambda x: x):
    """Return index of first item whose key equals target (case-insensitive for strings), else -1."""
    t = target.lower() if isinstance(target, str) else target
    for i, item in enumerate(items):
        k = key(item)
        if isinstance(k, str):
            k = k.lower()
        if k == t:
            return i
    return -1

def linear_search_records(records, city):
    """All records (dicts) belonging to a city, found by scanning every record."""
    return [r for r in records if r["city"].lower() == city.lower()]

def merge_sort(items, key=lambda x: x, reverse=False):
    """Stable merge sort. Returns a new sorted list."""
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left = merge_sort(items[:mid], key, reverse)
    right = merge_sort(items[mid:], key, reverse)
    return _merge(left, right, key, reverse)

def _merge(left, right, key, reverse):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        take_left = key(left[i]) >= key(right[j]) if reverse else key(left[i]) <= key(right[j])
        if take_left:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out
