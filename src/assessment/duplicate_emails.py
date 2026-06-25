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
