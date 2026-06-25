# Technical Assessment Solution

## Question 1: Debugging and Optimization

### Issues in the Original Code

The original function compares every user with every other user, including itself. That means each email always matches at least once, so even unique emails are incorrectly added to `duplicates`. It also compares pairs twice: user A with user B and user B with user A. For duplicate emails, the same email may be appended multiple times.

Other problems:

- Time complexity is `O(n^2)` because of the nested loops.
- The output is not unique.
- The function does not normalize casing or whitespace.
- It has no guard for missing, blank, or invalid email values.

### Corrected and Improved Code

```python
from collections.abc import Iterable
from typing import Any


def normalize_email(email: str) -> str:
    return email.strip().lower()


def find_duplicate_emails(users: Iterable[dict[str, Any]]) -> list[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()

    for user in users:
        email = user.get("email")
        if not isinstance(email, str) or not email.strip():
            continue

        normalized_email = normalize_email(email)
        if normalized_email in seen:
            duplicates.add(normalized_email)
        else:
            seen.add(normalized_email)

    return sorted(duplicates)
```

### Why the Bug Occurs

The condition `users[i]["email"] == users[j]["email"]` is true when `i == j`, so every user matches itself. The nested loops also scan all combinations instead of only checking whether an email has already appeared.

### Complexity Comparison

| Version | Time | Space | Reason |
| --- | --- | --- | --- |
| Original | `O(n^2)` | `O(d)` | Every user is compared with every other user. |
| Improved | `O(n)` | `O(n)` | Each user is processed once using hash sets. |

## Question 2: System Design

The full design is in `docs/library_checkout_system.md`.

### Summary

Use a `checkouts` table that stores every checkout event. Active duplicate checkouts are prevented by a partial unique index:

```sql
CREATE UNIQUE INDEX uniq_active_checkout_per_student_book
ON checkouts (student_id, book_id)
WHERE status = 'active';
```

This design satisfies all requirements:

- Duplicate active checkouts are prevented at the database level.
- Re-checkout is allowed after the previous row is marked `returned`.
- Simultaneous requests are handled safely by the unique constraint inside a transaction.
- Full history is preserved because old checkout rows are closed, not overwritten.

## Question 3: Intelligent Matching System

### Scoring Model

The recommendation engine uses a weighted score out of 100:

| Factor | Weight | Logic |
| --- | ---: | --- |
| Subject similarity | 40 | Direct specialization, token overlap, and related terms. |
| Skill level compatibility | 25 | Full score when tutor covers the student's level. |
| Availability overlap | 20 | Full score when at least one time slot overlaps. |
| Location preference | 15 | Full score for same campus/location. |

### Algorithm

```text
for each student:
  score every tutor against the student
  calculate factor-level explanations
  sort tutors by confidence score descending
  return strong matches above threshold
  if no strong match exists, return the best available match with a weak-match flag
```

### Sample Result

| Student ID | Tutor ID | Confidence Score | Reasoning |
| ---: | ---: | ---: | --- |
| 1 | 101 | 92 | Python topics are closely related, level overlaps, availability matches, location matches. |
| 2 | 102 | 85 | Data Structures is a direct subject match, level matches, availability matches, location differs. |

### No Strong Match Handling

The system uses `70` as the default strong-match threshold. If every tutor scores below that threshold, it still returns the best available tutor, but marks `is_strong_match=False` so the application can show "no strong match found" or ask a coordinator to review manually.

### Scalability Notes

For small data, scoring all tutors per student is acceptable. For larger data, filter candidates first by subject tags, level range, and availability before scoring. Subject matching can later be upgraded to search indexes, embeddings, or a taxonomy without changing the final scoring contract.
